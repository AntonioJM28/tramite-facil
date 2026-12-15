# Trámite Fácil

Copiloto accesible que guía paso a paso en trámites digitales. Sube una foto de un formulario de prueba y la app te explica cada campo en lenguaje simple, te lo lee en voz alta y lo adapta a tu idioma.

**Reto 3: Impacto Social** (Código Facilito x AWS)

- **Demo en línea:** (https://twxjon9g01--tramite-facil.amplify.app)
- **Video de presentación (máx. 5 min):** (https://drive.google.com/file/d/1x9aFmaLiE_X03zSOpWw2Dl13ci-cEgLt/view?usp=sharing)
- **Autor:** Antonio Miranda ([LinkedIn](https://www.linkedin.com/in/antoniomirandajm) · [GitHub](https://github.com/AntonioJM28/tramite-facil))

## El problema

Muchos trámites en línea (citas médicas, formularios, inscripciones) usan lenguaje burocrático y se piensan para un usuario "promedio". Quedan fuera personas con discapacidad visual o cognitiva, adultos mayores, personas con baja alfabetización digital y quienes hablan otro idioma. El resultado: abandonan el trámite o dependen de otra persona.

## Cómo funciona

1. La persona sube una foto (PNG o JPG) de un formulario de prueba, o usa un formulario de ejemplo.
2. Un modelo multimodal de Amazon Bedrock "ve" el formulario, identifica sus campos y los explica en lenguaje simple, **un paso por pantalla**.
3. Puede escuchar cada paso en voz alta y elegir idioma (español, inglés, portugués).
4. Al final recibe un resumen de lo completado y lo que falta.

## Arquitectura

```mermaid
flowchart LR
  U[Persona usuaria<br/>navegador] --> A[AWS Amplify<br/>frontend]
  A -->|POST| G[API Gateway<br/>HTTP API]
  G --> L[AWS Lambda<br/>Python 3.12]
  L -->|guarda el formulario| S[(Amazon S3)]
  L -->|lee, explica y traduce| B[Amazon Bedrock<br/>Nova Lite multimodal]
  L -->|voz| P[Amazon Polly]
  L -.->|permisos| I[IAM]
  L -.->|logs| C[CloudWatch]
```

## Servicios de AWS

| Servicio | Para qué |
|---|---|
| AWS Amplify | Hosting del frontend con URL pública |
| Amazon API Gateway | Entrada HTTP a la solución |
| AWS Lambda | Backend serverless que orquesta el flujo |
| Amazon S3 | Almacenamiento temporal de los formularios subidos |
| Amazon Bedrock (Nova Lite) | Lee la imagen del formulario, explica cada campo y adapta el idioma |
| Amazon Polly | Lee las instrucciones en voz alta |
| IAM / CloudWatch | Permisos y registros |

## Decisiones de diseño

- **Un solo modelo multimodal** reemplaza a varias piezas (lectura de documento y traducción), lo que reduce la complejidad y el costo.
- **Plan B:** si la lectura del formulario falla, la app continúa con campos de ejemplo para que la experiencia no se interrumpa. Si la voz de Polly no responde, se usa la voz del navegador.
- **Accesibilidad desde el inicio:** un paso por pantalla, alto contraste, botones grandes, tipografía legible, lectura en voz alta y etiquetas para lectores de pantalla.
- **Serverless:** sin servidores que mantener; se paga solo por uso.
- **Solo datos de prueba:** la app no debe usarse con documentos reales. Al modelo se le instruye ignorar cualquier dato personal escrito en el formulario. Los formularios de `samples/` son inventados.

## Métricas

- Tiempo de respuesta promedio: [COMPLETAR con CloudWatch]
- Costo estimado por trámite: [COMPLETAR con la calculadora de precios de AWS]

## Estructura del repositorio

```
backend/lambda_function.py   Lambda (Python)
frontend/index.html          Interfaz accesible
infra/iam-policy.json        Política IAM de ejemplo para la Lambda
samples/                     Formularios de prueba inventados
```

## Cómo desplegarlo

1. Crear un bucket de S3 y una Lambda (Python 3.12, timeout 60 s, 512 MB) con el contenido de `backend/lambda_function.py`.
2. Configurar las variables de entorno `BUCKET` y `MODEL_ID` (por ejemplo `amazon.nova-lite-v1:0`).
3. Adjuntar al rol de la Lambda la política de `infra/iam-policy.json` (reemplazando `TU-BUCKET`).
4. Crear una HTTP API en API Gateway con la Lambda como integración y CORS habilitado.
5. En `frontend/index.html`, reemplazar `PEGA_AQUI_TU_URL_DE_API_GATEWAY` por la URL de la API y publicar el archivo en AWS Amplify.

La política IAM es amplia para el contexto de la competencia; en producción se restringiría por recurso.

## Trabajo futuro

- Lectura de PDF y mayor precisión con Amazon Textract.
- Traducción dedicada con Amazon Translate y dictado con Amazon Transcribe.
- Filtro de datos personales con Bedrock Guardrails.
- Cuentas de usuario, historial de trámites y catálogo de trámites.
