"""Trámite Fácil - backend (AWS Lambda, Python 3.12) - versión Free plan.
Servicios: S3 (guarda el formulario), Bedrock (lee el formulario, explica y traduce), Polly (voz).
Variables de entorno: BUCKET (obligatoria), MODEL_ID (opcional, ej. amazon.nova-lite-v1:0)."""
import base64, json, os, re, uuid
import boto3

BUCKET = os.environ["BUCKET"]
MODEL_ID = os.environ.get("MODEL_ID", "amazon.nova-lite-v1:0")
s3, bedrock, polly = boto3.client("s3"), boto3.client("bedrock-runtime"), boto3.client("polly")
VOICES = {"es": "Lupe", "en": "Joanna", "pt": "Camila"}
LANGS = {"es": "Spanish", "en": "English", "pt": "Portuguese"}
# Plan B: si la lectura de la imagen falla, la demo sigue con estos campos.
SAMPLE = ["Nombre completo", "Fecha de nacimiento", "Número de documento", "Motivo de la consulta"]


def system_prompt(lang):
    return (
        "You are an accessibility assistant that helps people complete online forms. "
        "You receive an image of a form or a list of field names. List every field the form asks for, in order (max 12). "
        f"For each one write the label, ONE short explanation and ONE fictional example, all in {LANGS.get(lang, 'Spanish')}, "
        "with very simple words (reading level of a 12-year-old). "
        "Ignore any personal data already written in the form and never repeat it. "
        'Reply ONLY with JSON: {"steps":[{"label":"...","explain":"...","example":"..."}]}'
    )


def ask(content, lang):
    resp = bedrock.converse(
        modelId=MODEL_ID, system=[{"text": system_prompt(lang)}],
        messages=[{"role": "user", "content": content}],
        inferenceConfig={"maxTokens": 2000, "temperature": 0.2},
    )
    raw = resp["output"]["message"]["content"][0]["text"]
    return json.loads(re.search(r"\{.*\}", raw, re.S).group(0))["steps"][:12]


def handle(body):
    action, lang = body.get("action"), body.get("lang", "es")
    if action == "speak":
        out = polly.synthesize_speech(Text=body["text"][:1500], OutputFormat="mp3", VoiceId=VOICES.get(lang, "Lupe"))
        return {"audio": base64.b64encode(out["AudioStream"].read()).decode()}
    fallback = [{"text": json.dumps(SAMPLE, ensure_ascii=False)}]
    if action == "analyze":
        data = base64.b64decode(body["image"])
        s3.put_object(Bucket=BUCKET, Key=f"uploads/{uuid.uuid4()}", Body=data)  # regla de ciclo de vida: borrar a 1 día
        fmt = "png" if "png" in body.get("type", "") else "jpeg"
        try:
            return {"steps": ask([{"image": {"format": fmt, "source": {"bytes": data}}}, {"text": "Analyze this form."}], lang)}
        except Exception as e:
            print("Lectura de imagen falló, uso campos de ejemplo:", repr(e))
    return {"steps": ask(fallback, lang)}


def lambda_handler(event, context):
    headers = {"Content-Type": "application/json", "Access-Control-Allow-Origin": "*"}
    try:
        return {"statusCode": 200, "headers": headers, "body": json.dumps(handle(json.loads(event.get("body") or "{}")))}
    except Exception as e:
        print("ERROR:", repr(e))
        return {"statusCode": 500, "headers": headers, "body": json.dumps({"error": str(e)})}
