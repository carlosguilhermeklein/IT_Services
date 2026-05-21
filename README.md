<div align="center">

# 🌐 IT Services Hub

**Uma plataforma integrada, elegante e de alto desempenho para gestão de infraestrutura, redes e serviços corporativos de TI.**

[![Python Version](https://img.shields.io/badge/python-3.9%2B-blue.svg)](https://www.python.org/)
[![Flask](https://img.shields.io/badge/flask-%23000.svg?style=flat&logo=flask&logoColor=white)](https://flask.palletsprojects.com/)
[![SQLite](https://img.shields.io/badge/sqlite-%2307405e.svg?style=flat&logo=sqlite&logoColor=white)](https://www.sqlite.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

</div>

---

## 📖 Sobre o Projeto

O **IT Services Hub** nasceu da necessidade de centralizar as operações do dia a dia do setor de Tecnologia da Informação. Ele consolida painéis de acesso, gestão de endereços IP (IPAM), controle de custos de linhas corporativas e monitoramento de ativos de rede em uma única interface *web* intuitiva, veloz e construída com as melhores práticas de UI/UX.

### ✨ Principais Recursos

- 🔗 **Smart Hub (`/`)**: Um painel central com layout dinâmico que unifica todos os atalhos, plataformas de gestão, ERPs e firewalls usados pela equipe. Inclui também um *ticker* em tempo real com as últimas notícias de tecnologia e segurança da informação (integrado via RSS).
- 📡 **IP Manager (`/ips`)**: Sistema avançado de IPAM (*IP Address Management*). Permite criar sub-redes (com cálculo CIDR automático), rastrear dispositivos ativos, reservar IPs estáticos e registrar o *status* do DHCP. Tudo acompanhado por um histórico detalhado de auditoria e logs de alterações.
- 📱 **Mobile Control (`/linhas`)**: Plataforma financeira para controle e auditoria de faturas de telefonia corporativa. Gestão completa de linhas ativas e inativas distribuídas por centros de custo e operadoras.
- ⏱️ **Monitoramento de Ativos (`/monitoramento`)**: Motor de scanner nativo para verificação de *uptime*. Cadastre IPs ou domínios para testar rotas via ICMP (*Ping*) ou fazer varreduras de portas TCP específicas para atestar o funcionamento de serviços críticos.
- 🛠️ **Ferramentas de Rede (`/ferramentas`)**: Canivete suíço direto no navegador! Contém utilitários como disparador de *Magic Packets* (Wake-on-LAN), calculadoras avançadas de sub-redes, ping reverso e *port scanners* avulsos.

---

## 🏗️ Arquitetura e Tecnologias

O sistema segue uma arquitetura modular utilizando **Blueprints** do Flask, garantindo escalabilidade e facilidade na manutenção do código.

- **Backend**: Python 3 | Flask | Werkzeug
- **Banco de Dados**: SQLite3 (desacoplado em múltiplos bancos para separar contextos de Redes e Linhas)
- **Frontend**: HTML5 Semântico | Vanilla CSS (Variáveis CSS, CSS Grid/Flexbox) | JavaScript ES6+
- **APIs de Terceiros**: rss2json (Para o fluxo de notícias RSS no Hub)

---

## 🚀 Como Começar

Siga os passos abaixo para implantar a aplicação em seu ambiente local ou servidor.

### Pré-requisitos
- Python 3.9 ou superior.
- Git instalado.

### 1. Clonando o Repositório

Faça o clone oficial através do GitHub:

```bash
git clone https://github.com/carlosguilhermeklein/IT_Services.git
cd IT_Services
```

### 2. Configurando o Ambiente Virtual (Recomendado)

É altamente recomendado o uso de um `venv` para não conflitar com bibliotecas do SO.

**No Windows:**
```bash
python -m venv venv
venv\Scripts\activate
```

**No Linux/macOS:**
```bash
python3 -m venv venv
source venv/bin/activate
```

### 3. Instalação de Dependências

Instale os pacotes requeridos contidos no arquivo `requirements.txt`:

```bash
pip install -r requirements.txt
```

### 4. Inicialização do Banco de Dados

Por questões de segurança da informação, o sistema não versiona dados sensíveis. Você precisará gerar a estrutura das tabelas na sua primeira execução. Rode o comando abaixo para realizar o setup automático dos bancos `ip_manager.db` e `linhas.db`:

```bash
python init_database.py
```
> **Nota de Segurança:** Este script criará a infraestrutura inicial do Hub e também o usuário administrador padrão do sistema.
> - **Usuário:** `admin`
> - **Senha:** `admin`
> 
> *Aconselhamos a troca imediata desta senha após o primeiro acesso através do painel "Usuários".*

### 5. Iniciando o Servidor

O ponto de entrada principal (`entrypoint`) da aplicação está contido no módulo `Ips/app.py`. Para iniciar o servidor web:

```bash
python Ips/app.py
```

Pronto! A aplicação estará acessível no seu navegador no endereço: **`http://localhost:5000`**

---

## 🤝 Contribuição

Contribuições são sempre muito bem-vindas! Se você tiver ideias para novas ferramentas (como geração de chaves SSH, geradores de senha, testes SSL, etc.) ou quiser corrigir algum *bug*:

1. Faça um **Fork** do projeto
2. Crie uma *Branch* para sua Feature (`git checkout -b feature/NovaFerramenta`)
3. Faça o *Commit* das suas alterações (`git commit -m 'feat: Adicionando nova ferramenta XYZ'`)
4. Faça o *Push* para a Branch (`git push origin feature/NovaFerramenta`)
5. Abra um **Pull Request**

---

<div align="center">
  <p>Construído com ❤️ e focado em produtividade.</p>
  <b><a href="https://github.com/carlosguilhermeklein">Made By cgklein</a></b>
</div>
