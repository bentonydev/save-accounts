# Salva_TG

Ferramenta pessoal de **backup do código de login do Telegram**, feita pra rodar no **Termux**.

Serve pra um cenário específico: se você um dia perder o número e o e-mail da sua conta, uma sessão salva em outro aparelho ainda consegue **receber o código de login** que o Telegram manda. Este bot mantém essa sessão e mostra o código em tempo real quando ele chega.

> ⚠️ **Use somente nas suas próprias contas.** Uma ferramenta que captura código de login é o mesmo tipo de coisa que golpista usa pra roubar conta alheia. Por isso, adicionar uma conta aqui exige o login real dela (número + código + senha 2FA) — ou seja, você prova que a conta é sua.

---

## 📁 Estrutura

```
Salva_TG/
├── bot.py             # o programa principal
├── README.md          # este arquivo
├── requirements.txt   # dependências
└── sessions/          # onde ficam salvas as sessões das suas contas
    └── contas.json    # criado automaticamente ao adicionar a 1ª conta
```

---

## ✅ Requisitos

- **Python 3.9+** (o Termux já traz uma versão recente)
- **Telethon 1.44.0** ou superior
- `api_id` e `api_hash`, criados em https://my.telegram.org → *API development tools*

---

## 🚀 Instalação no Termux

```bash
# 1. Instale o Python
pkg update -y && pkg install python -y

# 2. Entre na pasta do projeto
cd Salva_TG

# 3. Instale as dependências
pip install -r requirements.txt

# 4. Configure suas credenciais (pegas em my.telegram.org)
export TG_API_ID="seu_api_id"
export TG_API_HASH="seu_api_hash"

# 5. Rode
python bot.py
```

> 💡 Pra não digitar o `export` toda vez, adicione essas duas linhas no fim do
> arquivo `~/.bashrc` do Termux. Aí elas carregam sozinhas ao abrir o app.

---

## 🖥️ Como usar

Ao rodar `python bot.py`, aparece o painel:

```
1. Adicionar conta
2. Entrar na conta (pegar código)
3. Remover conta
0. Sair
```

### 1 — Adicionar conta
Faz o login completo da sua conta:
1. Você escolhe um **apelido** (ex: `Scil`).
2. Digita o **número com DDI** (ex: `+5511999999999`).
3. Digita o **código** que o Telegram enviar.
4. Se tiver **2FA**, digita a senha.

A sessão fica salva em `sessions/contas.json`.

### 2 — Entrar na conta
Mostra as contas salvas:
```
3 conta(s) salva(s):
1. ...
2. ...
3. ...
```
Você escolhe o número e o bot fica **escutando em tempo real**. Assim que o
Telegram mandar um código novo, ele aparece na tela na hora. Ele também mostra
o último código que já tinha chegado, caso você tenha pedido antes.

Aí é só usar esse código pra entrar na conta no aparelho novo.

### 3 — Remover conta
Apaga uma conta salva da lista.

---

## 🔒 Segurança (leia isto)

- A pasta `sessions/` dá **acesso total** às contas. Não compartilhe, não suba pra nuvem pública, não mande pra ninguém.
- Mantenha a **Verificação em Duas Etapas + e-mail de recuperação** ativos em todas as contas. **Essa é a proteção principal** contra perder o acesso — este bot é uma camada extra, não o plano único.
- Se perder o celular, apague `sessions/contas.json` (ou limpe o aparelho remotamente).

---

## ❓ Problemas comuns

| Situação | O que fazer |
|---|---|
| `Faltou configurar API_ID / API_HASH` | Rode os dois `export` antes de abrir o bot. |
| `A sessão dessa conta expirou` | A sessão foi encerrada no Telegram. Use a opção 1 pra adicionar de novo. |
| Código não aparece | Confirme que você pediu o login em **outro** aparelho e que a conta certa está selecionada. |
| Erro ao instalar (`cryptg`) | Opcional, só acelera. Pode ignorar ou rodar `pkg install rust -y` antes. |
