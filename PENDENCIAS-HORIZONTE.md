# Horizonte — Caderno de erros e ponte Google

## Implementado na branch de trabalho

- O Caderno de Erros existe em `feat/caderno-erros-google-bridge`, funciona offline e integra o estado local do Painel.
- A Central oferece sincronização opcional por snapshots criptografados do Painel e do Estúdio.
- A conexão usa Google Identity Services e pede somente o escopo `https://www.googleapis.com/auth/drive.appdata`; não grava token OAuth permanente.
- O Client ID público OAuth Web já é o valor inicial no formulário da Central. Nenhum client secret está no código.
- A restauração requer confirmação e preserva cópia local dos estados atuais.
- A Central tem atalhos para documentos Google; a planilha Caderno de Erros permanece separada e sem sincronização automática de linhas.

## Configuração Google Cloud

- Projeto OAuth e Google Drive API configurados.
- App OAuth está em modo Testing; o usuário titular foi incluído como usuário de teste.
- O escopo registrado limita o acesso à pasta privada `appDataFolder`; demais arquivos e pastas do Drive ficam fora do alcance.
- Origem JavaScript prevista: `https://mesquita1991-backup-drdotviniciusmesq.github.io`.
- O Client ID é público e está configurado no frontend; o client secret não deve ser usado em aplicação estática.

## Publicação e etapas restantes

- Repositório de backup: `mesquita1991-backup-drdotviniciusmesq/ppgdh-2027-estudos-backup`; histórico e branches originais foram preservados.
- A funcionalidade está no PR #1, ainda como rascunho: https://github.com/mesquita1991-backup-drdotviniciusmesq/ppgdh-2027-estudos-backup/pull/1.
- A alteração está isolada na branch de trabalho; `main` mantém a cópia importada.
- Ainda faltam integrar o PR, habilitar publicação Pages da versão revisada e confirmar autenticação OAuth no endereço publicado.
- Vercel e Cloudflare não têm um projeto Horizonte vinculado; não foram usados para evitar publicar na conta/projeto errado.
- Links dos documentos Google foram omitidos deste arquivo porque o repositório é público. Eles permanecem na própria Central e no Drive do titular.
