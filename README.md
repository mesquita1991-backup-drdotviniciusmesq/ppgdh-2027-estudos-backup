# Horizonte PPGDH 2027

PWA estático com uso offline. O progresso, o projeto, o Laboratório, a inscrição e o Caderno de Erros continuam no armazenamento local do navegador.

## Google Drive

Na página **Google Drive**, conecte a conta única `dr.viniciusmesquita@gmail.com`, crie uma senha local (mínimo 12 caracteres) e escolha **Salvar backup no Drive**. Cada salvamento cria um arquivo criptografado novo na pasta **Horizonte - Backups**. Para restaurar, conecte a mesma conta, use a senha e confirme a restauração. O estado local é preservado antes de qualquer substituição.

O token Google fica apenas na memória da aba; a senha não é enviada ao Google. O backup não é automático: salvar e restaurar são ações explícitas. Offline, o app continua funcionando como antes.

## Caderno de Erros

Já existe no Painel e é incluído em `horizonte-ppgdh-line3-v3.errors`, portanto entra no backup do progresso.

## Publicação

GitHub Pages serve a versão estática; o service worker guarda os arquivos do app para uso offline. Os dados pessoais só saem do navegador quando o titular solicita um backup no Google Drive.
