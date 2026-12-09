# Horizonte — Caderno de erros e ponte Google

## O que já está no código

- O Caderno de Erros existe na branch `feat/caderno-erros-google-bridge`. Ele grava tema, erro, motivo, correção, fonte e data de revisão no armazenamento local; continua funcionando offline.
- A Central tem conexão Google opcional com snapshots criptografados do Painel e do Estúdio. A autenticação usa Google Identity Services e o escopo restrito `drive.appdata`; não grava token permanente. A restauração pede confirmação e guarda cópia local dos estados atuais antes de restaurar.
- A Central agora oferece atalhos diretos para os documentos e a planilha online do Horizonte.

## Arquivos criados na conta dr.viniciusmesquita@gmail.com

- Pasta Horizonte — PPGDH 2027: https://drive.google.com/drive/folders/1Z3Z0LEpnptwlpgHDiuoeSKA8A-wAYARR
- Backups versionados: https://drive.google.com/drive/folders/1fvhCVIu6qxH_Pkf0vMGeI7ABQz3SzkjS
- Guia central: https://docs.google.com/document/d/1iB2F_NoPgnGtQDdvyzqRaFb9lu6ESh6EAddLVnLLC6M/edit
- Arquitetura da ponte: https://docs.google.com/document/d/1EBpsQNVOHwsJLUcNNPcVTOKql4VW4FDf2GRyfgoTBmM/edit
- Acesso, backup e restauração: https://docs.google.com/document/d/1LTKVLTZuSpBQB8gvcq43KGZTQMH1qRmEKff9K2VYiok/edit
- Planilha Caderno de Erros online: https://docs.google.com/spreadsheets/d/1c0brX2A-7pzHCCEvXWf-_oFm-fM1X9WF9WRDi1eFNdM/edit

## O que falta para ligar a conexão Google

- Criar/configurar um projeto no Google Cloud, ativar a Google Drive API e cadastrar um OAuth Client ID Web com a origem do site autorizado.
- Inserir esse Client ID na Central e autenticar a conta de backup.
- A planilha online é um recurso separado; o app ainda não sincroniza linhas automaticamente com ela. O Caderno de Erros offline já integra o estado preservado nos snapshots criptografados.

## Publicação e validação

- O repositório de backup foi importado para `mesquita1991-backup-drdotviniciusmesq/ppgdh-2027-estudos-backup`, preservando 131 commits e as branches `main` e `feat/caderno-erros-google-bridge`.
- A alteração com o Caderno e a ponte ainda está na branch de trabalho; a branch `main` do backup continua sendo a cópia importada.
- A integração Google requer OAuth Client ID antes de poder autenticar. Ainda não foi feito deploy próprio no Cloudflare ou Vercel.
