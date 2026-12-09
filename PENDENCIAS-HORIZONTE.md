# Horizonte — pendências e integração online

## Caderno de erros
Implementado em `app.js` na branch `feat/caderno-erros-google-bridge` e proposto no PR #1. O módulo mantém os registros no mesmo estado local do app, funciona offline e permite registrar erro, causa, correção, fonte e data para revisar.

## Ponte opcional com Google Drive
- Manter o modo offline e o armazenamento local como padrão.
- Adicionar conexão online opcional para criar uma pasta própria do Horizonte e sincronizar um backup versionado do estado, com restauração explícita e cópia de segurança antes de sobrescrever.
- Usar autenticação Google autorizada pelo próprio titular, sem armazenar senha ou token permanente no app.
- Restringir o acesso aos arquivos criados pelo Horizonte (`drive.file`) e tratar conflito entre dispositivos antes de substituir dados.
- Não apagar, migrar ou sobrescrever o progresso local durante a conexão inicial.

## Bloqueio operacional atual
A conexão Drive disponível está autenticada como `contato@vinicius.med.br`, enquanto o destino solicitado é `dr.viniciusmesquita@gmail.com`. Não criar arquivos nem conceder permissões na conta diferente. O repositório de backup informado (`mesquita1991-backup-drdotviniciusmesq`) também não aparece nos perfis GitHub conectados. Retomar a criação dos documentos, a cópia do projeto para esse repositório e a configuração da ponte após conectar as contas corretas.
