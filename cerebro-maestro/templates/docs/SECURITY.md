<!-- docs-init: generado {{fecha}} @ {{commit}} -->
# Guía de seguridad — {{proyecto}}

> Guía interna para quien edite el código (personas o agentes). Nunca escribas aquí
> valores de llaves: solo dónde viven y cómo se llaman.

## 01 Propósito
Qué protege este proyecto y por qué: {{datos de clientes / dinero / acceso a la máquina}}.

## 02 Principios
- [ ] Mínimo privilegio: cada llave y cada rol con el acceso justo.
- [ ] Ningún secreto en el código, en los docs ni en el historial de git.
- [ ] Validar toda entrada que venga de fuera (formularios, webhooks, APIs).
- [ ] Ante la duda, preguntar antes de tocar datos de producción.

## 03 Autenticación y roles
- [ ] Cómo se autentica la gente: {{proveedor / PIN / ninguno}}
- [ ] Roles o portales y qué ve cada uno: {{lista}}
- [ ] Rutas o endpoints que deben exigir sesión: {{lista}}

## 04 Llaves y variables de entorno
| Variable | Para qué | Dónde vive |
|---|---|---|
{{solo NOMBRES; dónde vive = .env.local / panel de Vercel / Fly secrets / etc.}}
- [ ] `.env.example` al día con todos los nombres.
- [ ] Las llaves de servicio (service_role, tokens admin) solo en el servidor, nunca en el cliente.

## 05 Datos sensibles
- [ ] Qué datos sensibles maneja: {{lista}}
- [ ] Dónde se guardan y quién puede leerlos (RLS, permisos): {{detalle}}
- [ ] Qué nunca debe salir en logs, capturas o mensajes.

## 06 API y backend
- [ ] Endpoints públicos y cómo se protegen (secreto de webhook, firma, rate limit).
- [ ] Endpoints de cron o internos protegidos con secreto.
- [ ] Servidores locales escuchan solo en `127.0.0.1`.

## 07 Dependencias
- [ ] Versiones con vulnerabilidades conocidas: {{lista o "ninguna conocida"}}
- [ ] Revisar `npm audit` / equivalente antes de cada release grande.

## 08 Pendientes de auditoría
{{hallazgos abiertos: llaves por rotar, endpoints abiertos, ramas de hardening sin mergear. Con archivo, nunca con valor}}

## 09 Respuesta a incidentes
- [ ] Si se filtra una llave: rotarla en {{proveedor}}, actualizarla en {{dónde vive}}, revisar logs.
- [ ] A quién avisar: {{responsable}}
- [ ] Anotar el incidente en la nota del proyecto en el vault.
