# ☕ Coffee Shop - Sistema Completo de Gestão

**Sistema profissional completo para cafeterias** com API moderna, interface intuitiva e dashboard analítico em tempo real.

![Coffee Shop](https://img.shields.io/badge/Coffee%20Shop-Sistema%20Completo-8B4513?style=for-the-badge&logo=coffee)
![Python](https://img.shields.io/badge/Python-3.8+-3776AB?style=for-the-badge&logo=python)
![FastAPI](https://img.shields.io/badge/FastAPI-009688?style=for-the-badge&logo=fastapi)
![Streamlit](https://img.shields.io/badge/Streamlit-FF4B4B?style=for-the-badge&logo=streamlit)
![Power BI](https://img.shields.io/badge/Power%20BI-F2C811?style=for-the-badge&logo=powerbi)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-336791?style=for-the-badge&logo=postgresql)

## 🎯 **Visão Geral**

Sistema integrado para gestão completa de cafeterias, desenvolvido com tecnologias modernas e interface profissional. Inclui controle de estoque, gestão de pedidos, análise de vendas e dashboard em tempo real.

![Dashboard Power BI](screenshots/dashboard-powerbi.png)
*Dashboard profissional com tema coffee shop e métricas em tempo real*

## 🚀 **Funcionalidades Principais**

### 📱 **Interface Streamlit (4 Perfis de Usuário)**

#### 🌐 **Tela Pública** (Sem login necessário)
- ✅ Cardápio completo com filtros por categoria
- ✅ Visualização de produtos, preços e ingredientes
- ✅ Design responsivo e atrativo
- ✅ Informações nutricionais e descrições

![Cardápio Público](screenshots/cardapio-publico.png)
*Interface pública com tema coffee shop e produtos organizados por categoria*

#### 🛍️ **Tela Cliente** (Clientes cadastrados)
- ✅ **Cardápio Interativo**: Seleção de produtos com tamanhos (P/M/G)
- ✅ **Carrinho de Compras**: Gestão completa de itens
- ✅ **Finalização de Pedidos**: Balcão, Mesa ou Delivery
- ✅ **Histórico Completo**: Todos os pedidos com status em tempo real
- ✅ **Personalização**: Observações e preferências especiais

![Interface Cliente](screenshots/interface-cliente.png)
*Área do cliente com carrinho de compras e histórico de pedidos*

#### 👨‍🍳 **Tela Staff** (Funcionários)
- ✅ **Gerenciamento de Pedidos**: Visualização de todos os pedidos ativos
- ✅ **Controle de Status**: Pendente → Preparando → Pronto → Entregue
- ✅ **Dashboard Operacional**: Métricas do dia para operação
- ✅ **Filtros Avançados**: Por status, horário e tipo de entrega
- ✅ **Interface Otimizada**: Foco na eficiência operacional

![Tela Staff](screenshots/tela-staff.png)
*Interface para funcionários com controle de pedidos e mudança de status*

#### 👑 **Tela Admin** (Administradores)
- ✅ **Dashboard Executivo**: Visão completa das vendas e performance
- ✅ **Relatórios Avançados**: Análises por período e tendências
- ✅ **Gestão de Usuários**: Controle de funcionários e clientes
- ✅ **Métricas Estratégicas**: Ticket médio, produtos top, crescimento

![Tela Admin](screenshots/tela-admin.png)
*Dashboard administrativo com métricas executivas e relatórios avançados*

### 🎨 **Tema Visual Coffee Shop**
- ✅ **Paleta de Cores**: Tons de café (marrom, laranja, bege)
- ✅ **Typography**: Fontes modernas e legíveis
- ✅ **UX Otimizada**: Interface intuitiva e responsiva
- ✅ **Elementos Visuais**: Ícones e gradientes temáticos

![Login Screen](screenshots/login-screen.png)
*Tela de login com autenticação JWT e design coffee shop*

### 📊 **Dashboard Power BI**

#### **6 Visualizações Profissionais:**
1. **📈 KPI Total de Vendas**: Acompanhamento de receita
2. **📊 KPI Total de Pedidos**: Volume de transações
3. **💰 KPI Ticket Médio**: Valor médio por pedido
4. **📈 Vendas por Dia**: Tendência temporal de vendas
5. **🥧 Tipos de Entrega**: Distribuição balcão/mesa/delivery
6. **📊 Top Produtos**: Ranking dos produtos mais vendidos

#### **Características do Dashboard:**
- ✅ **DirectQuery**: Atualizações em tempo real
- ✅ **Design Temático**: Visual coffee shop com imagens de fundo
- ✅ **Interatividade**: Cross-filtering entre gráficos
- ✅ **Responsivo**: Versão mobile otimizada

### 🔧 **API FastAPI Robusta**

#### **Recursos Técnicos:**
- ✅ **Autenticação JWT**: Segurança com tokens
- ✅ **Autorização**: Diferentes níveis de acesso (Cliente/Staff/Admin)
- ✅ **Documentação Automática**: Swagger UI integrada
- ✅ **Validação de Dados**: Schemas Pydantic robustos
- ✅ **CORS Habilitado**: Integração com frontend

#### **Endpoints Principais:**
- 🔐 **Autenticação**: `/auth/login`, `/auth/registro`
- 🛍️ **Produtos**: `/produtos`, `/categorias`
- 📋 **Pedidos**: `/pedidos`, `/pedidos/meus`
- 👨‍💼 **Admin**: `/admin/dashboard`, `/admin/pedidos`

### 🗄️ **Banco de Dados PostgreSQL**

#### **Modelagem Profissional:**
- ✅ **5 Tabelas Principais**: Usuários, Categorias, Produtos, Pedidos, Itens
- ✅ **Relacionamentos**: Chaves estrangeiras bem definidas
- ✅ **Enums**: Status, tipos de entrega, tamanhos
- ✅ **Timestamps**: Rastreamento completo de datas
- ✅ **Validações**: Integridade referencial

## 🏗️ **Arquitetura do Sistema**

![Arquitetura](screenshots/arquitetura-sistema.png)
*Diagrama de arquitetura mostrando integração entre componentes*

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Streamlit     │    │    FastAPI      │    │   PostgreSQL    │
│   Frontend      │◄───┤   Backend       │◄───┤   Database      │
│                 │    │                 │    │                 │
│ • 4 Interfaces  │    │ • JWT Auth      │    │ • 5 Tables      │
│ • Tema Coffee   │    │ • CRUD APIs     │    │ • Relationships │
│ • Tempo Real    │    │ • Swagger Docs  │    │ • Validations   │
└─────────────────┘    └─────────────────┘    └─────────────────┘
         ▲                                              ▲
         │                                              │
         ▼                                              ▼
┌─────────────────┐                        ┌─────────────────┐
│    Power BI     │                        │   SQL Queries   │
│   Dashboard     │◄───────────────────────┤   Optimized     │
│                 │     DirectQuery        │                 │
│ • 6 Visuals     │                        │ • Aggregations  │
│ • Real-time     │                        │ • Joins         │
│ • Coffee Theme  │                        │ • Performance   │
└─────────────────┘                        └─────────────────┘
```

## 🛠️ **Stack Tecnológica**

### **Backend**
- **FastAPI** 0.104+ - Framework web moderno e rápido
- **SQLAlchemy** 2.0+ - ORM Python robusto
- **PostgreSQL** 15+ - Banco de dados relacional
- **Pydantic** 2.0+ - Validação de dados
- **JWT** - Autenticação segura
- **Passlib** - Hash de senhas

### **Frontend**
- **Streamlit** 1.28+ - Interface web interativa
- **Requests** - Cliente HTTP
- **Pandas** - Manipulação de dados

### **Analytics**
- **Power BI Desktop** - Dashboards profissionais
- **DirectQuery** - Conexão em tempo real
- **DAX** - Linguagem de fórmulas

### **Database**
- **PostgreSQL** 15+
- **pgAdmin** - Interface de administração

## 📦 **Instalação e Configuração**

### **1. Pré-requisitos**
```bash
# Python 3.8 ou superior
python --version

# PostgreSQL instalado e rodando
psql --version

# Power BI Desktop (opcional)
```

### **2. Clone o Repositório**
```bash
git clone https://github.com/seu-usuario/coffee-shop.git
cd coffee-shop
```

### **3. Instalar Dependências**
```bash
# Criar ambiente virtual
python -m venv venv

# Ativar ambiente (Windows)
venv\Scripts\activate

# Ativar ambiente (Linux/Mac)
source venv/bin/activate

# Instalar dependências
pip install -r requirements.txt
```

### **4. Configurar Banco de Dados**
```bash
# Criar banco PostgreSQL
createdb coffee_shop

# Configurar variáveis de ambiente
cp .env.example .env
# Editar .env com suas credenciais
```

### **5. Popular Banco com Dados Iniciais**
```sql
-- Execute no pgAdmin ou psql os comandos SQL do main.py
-- Inclui: categorias, produtos, usuários de teste
```

### **6. Executar Aplicação**
```bash
# Terminal 1 - API
python main.py

# Terminal 2 - Streamlit  
streamlit run app_streamlit.py
```

### **7. Configurar Power BI (Opcional)**
```
1. Abrir Power BI Desktop
2. Obter Dados → PostgreSQL
3. Servidor: localhost:5444
4. Banco: coffee_shop
5. Modo: DirectQuery
6. Criar visualizações
```

## 📊 **Screenshots do Sistema**

### **Interface Principal**
![Sistema Completo](screenshots/sistema-completo.png)
*Visão geral do sistema com todas as interfaces integradas*

### **Fluxo de Pedidos**
![Fluxo Pedidos](screenshots/fluxo-pedidos.png)
*Demonstração do fluxo completo desde o pedido até a entrega*

## 🌐 **URLs de Acesso**

- **🎯 Streamlit Interface**: http://localhost:8501
- **📡 API Documentation**: http://localhost:8080/docs
- **🔄 API Health Check**: http://localhost:8080/health
- **📊 Power BI**: Dashboard local

## 👥 **Usuários de Teste**

### **Administrador**
```
Email: admin@coffee.com
Senha: admin123
Acesso: Completo (dashboard, gestão, relatórios)
```

### **Funcionário**
```
Email: carlos@coffee.com  
Senha: 123456
Acesso: Operacional (pedidos, status, dashboard básico)
```

### **Cliente**
```
Email: joao@email.com
Senha: 123456
Acesso: Compras (cardápio, carrinho, histórico)
```

## 📊 **Dados de Demonstração**

### **Categorias Incluídas:**
- ☕ **Cafés**: Espresso, Cappuccino, Americano, Café com Leite
- 🥤 **Bebidas Geladas**: Sucos, Smoothies, Bebidas Detox
- 🥪 **Lanches**: Sanduíches, Croissants, Salgados
- 🍰 **Doces**: Bolos, Cheesecakes, Sobremesas

### **Preços por Tamanho:**
- **P (Pequeno)**: R$ 3,50 - R$ 8,00
- **M (Médio)**: R$ 4,50 - R$ 10,00  
- **G (Grande)**: R$ 5,50 - R$ 12,00

## 🔧 **Configurações Avançadas**

### **Atualização Automática Power BI**
```
1. Publicar dashboard no Power BI Service
2. Configurar Power BI Gateway
3. Agendar refresh a cada 15-30 minutos
4. Configurar alertas para metas
```

### **Performance Otimizada**
```sql
-- Índices recomendados
CREATE INDEX idx_pedidos_data ON pedidos(data_pedido);
CREATE INDEX idx_pedidos_status ON pedidos(status);
CREATE INDEX idx_itens_produto ON itens_pedido(produto_id);
```

### **Backup Automático**
```bash
# Script de backup diário
pg_dump coffee_shop > backup_$(date +%Y%m%d).sql
```

## 📈 **Métricas e KPIs**

### **Operacionais**
- 📊 **Total de Vendas**: Receita acumulada
- 📈 **Total de Pedidos**: Volume de transações
- 💰 **Ticket Médio**: Valor médio por pedido
- ⏱️ **Tempo Médio de Preparo**: Eficiência operacional
- 📋 **Taxa de Conversão**: Pedidos entregues vs total

### **Analíticas**
- 🏆 **Produtos Mais Vendidos**: Ranking por quantidade
- 📅 **Vendas por Período**: Tendências temporais
- 🚚 **Performance por Tipo de Entrega**: Balcão vs Delivery
- 👥 **Análise de Clientes**: Frequência e valor
- 📊 **Crescimento**: Comparativo mensal

## 🚀 **Próximas Funcionalidades**

### **Em Desenvolvimento**
- [ ] **Sistema de Estoque**: Controle de ingredientes
- [ ] **Programa de Fidelidade**: Pontos e recompensas
- [ ] **Notificações Push**: Alertas de pedidos prontos
- [ ] **Sistema de Avaliações**: Feedback dos clientes
- [ ] **Relatórios Avançados**: Export Excel/PDF
- [ ] **Multi-loja**: Gestão de múltiplas unidades

### **Melhorias Planejadas**
- [ ] **App Mobile**: Versão nativa iOS/Android
- [ ] **Integração PIX**: Pagamentos digitais
- [ ] **Chatbot**: Atendimento automatizado
- [ ] **IA Preditiva**: Previsão de demanda
- [ ] **Dashboard Financeiro**: Análise de custos e margem

## 🐛 **Troubleshooting**

### **Problemas Comuns**

#### **API não conecta**
```bash
# Verificar se PostgreSQL está rodando
sudo systemctl status postgresql

# Testar conexão do banco
psql -h localhost -p 5444 -U enterprisedb -d coffee_shop

# Verificar logs da API
tail -f api.log
```

#### **Streamlit não carrega**
```bash
# Verificar se API está rodando
curl http://localhost:8080/health

# Limpar cache do Streamlit
streamlit cache clear

# Reinstalar dependências
pip install --upgrade streamlit
```

#### **Power BI erro de conexão**
```
1. Verificar se API está ativa
2. Testar conexão PostgreSQL
3. Usar 127.0.0.1 em vez de localhost
4. Verificar firewall e portas
```

## 📚 **Documentação Adicional**

### **Recursos de Aprendizado**
- 📖 **FastAPI Docs**: https://fastapi.tiangolo.com/
- 🎨 **Streamlit Docs**: https://docs.streamlit.io/
- 📊 **Power BI Learning**: https://docs.microsoft.com/power-bi/
- 🐘 **PostgreSQL Guide**: https://www.postgresql.org/docs/

### **Tutoriais Específicos**
- 🔐 **JWT Authentication**: Como implementar autenticação segura
- 📊 **DAX Formulas**: Criar métricas avançadas no Power BI
- 🎨 **Streamlit Themes**: Personalizar interface visual
- 🗄️ **SQL Optimization**: Otimizar queries para performance

## 🤝 **Contribuindo**

### **Como Contribuir**
1. **Fork** o repositório
2. **Crie** uma branch para sua feature (`git checkout -b feature/nova-funcionalidade`)
3. **Commit** suas mudanças (`git commit -m 'Adiciona nova funcionalidade'`)
4. **Push** para a branch (`git push origin feature/nova-funcionalidade`)
5. **Abra** um Pull Request

### **Padrões de Código**
- **Python**: PEP 8
- **SQL**: Lowercase com underscores
- **Commits**: Mensagens descritivas em português
- **Documentação**: Comentários em código e README atualizado

## 📄 **Licença**

Este projeto está sob a **Licença MIT**. Veja o arquivo [LICENSE](LICENSE) para mais detalhes.

```
MIT License - Uso livre para fins comerciais e educacionais
```

## 👨‍💻 **Autor**

**Desenvolvido com ❤️**

- 📧 **Email**: lsludwig@inf.ufpel.edu.br
- 💼 **LinkedIn**: [www.linkedin.com/in/lucas-schneider-ludwig]
- 🐙 **GitHub**: [https://github.com/lucas26042002]
---

![Licença](https://img.shields.io/badge/Licença-MIT-green?style=for-the-badge)

**Sistema completo, testado e pronto para produção! ☕🚀**

---

*"O melhor sistema de gestão para cafeterias, desenvolvido com as tecnologias mais modernas do mercado."*