# Horizonte — PPGDH 2027

Portal independente e estático de preparação ao PPGDH 2027.

## Central de arquivos

Recebimento, edição local, encaminhamento, importação e geração de arquivos foram reunidos em `central.html`. Os módulos preservam suas áreas de edição e direcionam as operações de arquivo à Central.

Os dados continuam locais ao navegador. A Central usa IndexedDB para arquivos recebidos e mantém cópias dos estados anteriores antes de restaurações. O ZIP público em `assets/backups/` contém os arquivos do site, não o progresso pessoal dos usuários.
