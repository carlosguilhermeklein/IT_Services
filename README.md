# IT Services Hub

Um portal completo e integrado para gestão de sistemas e serviços de TI. Inclui módulos avançados para Gestão de Redes (IPAM), Auditoria de Linhas Móveis, Ferramentas de Rede e Painel de Monitoramento.

![IT Services Hub Screenshot](assets/computer.png)

## Funcionalidades Principais

- **Hub Principal (`/`)**: Um painel unificado com atalhos categorizados para as principais plataformas e sistemas usados na organização.
- **Módulo IP Manager (`/ips`)**: Gestão completa de sub-redes e controle de alocação de endereços IP via painel web, agrupando e dividindo dispositivos e sub-redes ativas.
- **Mobile Control (`/linhas`)**: Plataforma dedicada ao acompanhamento, custeio e auditoria de faturas de linhas móveis vinculadas a centros de custo e operadores.
- **Monitoramento (`/monitoramento`)**: Verificações ativas via `ping` e escaneamento de portas para visualizar em tempo real se os seus recursos estão operacionais.
- **Ferramentas (`/ferramentas`)**: Utilidades úteis integradas diretamente na interface web.

## Estrutura do Projeto

O sistema foi desenvolvido utilizando **Python** + **Flask** com o framework base rodando diretamente sobre arquivos nativos. 
A arquitetura é dividida em submódulos independentes ("Blueprints"):

- `Ips/`: Aplicação principal e módulo de gestão de IPs. O ponto de entrada da aplicação fica no `Ips/app.py`.
- `Linhas/`: Gerenciador financeiro das linhas móveis (Mobile Control).
- `Monitoramento/`: Motor backend de scanner de portas e ping.
- `Ferramentas/`: Serviços adicionais para gerência de infraestrutura.
- `assets/`: Ícones e imagens do sistema.

## Pré-requisitos

1. Python 3.9+ instalado no sistema operacional.
2. Ambiente isolado (Virtual Environment) recomendado.

## Instalação e Execução (Windows / Linux / Mac)

**1. Clone o repositório:**
```bash
git clone https://github.com/carlosguilhermeklein/it-services-hub.git
cd it-services-hub
```

**2. Instale as dependências via Pip:**
```bash
pip install -r requirements.txt
```

**3. Configure o Banco de Dados (Apenas na primeira execução):**
O projeto vem "limpo" (sem bancos de dados por questões de segurança). Rode o script de inicialização para que o Python construa os arquivos `.db` e a estrutura das tabelas locais.
```bash
python init_database.py
```
*(Após rodar o comando, o sistema criará o usuário administrador padrão: Login: `admin` / Senha: `admin`)*

**4. Inicie o Servidor:**
O motor do servidor web roda sob o módulo IPs:
```bash
python Ips/app.py
```

**5. Acesse no navegador:**
O sistema passará a rodar em `http://localhost:5000` (ou `http://127.0.0.1:5000`).

---

**Made By [cgklein](https://github.com/carlosguilhermeklein)**
