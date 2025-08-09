import streamlit as st
import requests
import json
from datetime import datetime, date
import pandas as pd
from typing import Dict, List, Optional

# =================== CONFIGURAÇÃO ===================

# URL da API (ajuste conforme necessário)
API_BASE_URL = "http://localhost:8080"

# Configuração da página
st.set_page_config(
    page_title="Coffee Shop",
    page_icon="☕",
    layout="wide",
    initial_sidebar_state="expanded"
)

# =================== UTILITÁRIOS ===================

class APIClient:
    def __init__(self, base_url: str):
        self.base_url = base_url
        self.session = requests.Session()
    
    def set_token(self, token: str):
        """Define o token JWT para autenticação"""
        self.session.headers.update({"Authorization": f"Bearer {token}"})
    
    def clear_token(self):
        """Remove o token de autenticação"""
        if "Authorization" in self.session.headers:
            del self.session.headers["Authorization"]
    
    def get(self, endpoint: str, params: Dict = None):
        """GET request"""
        try:
            response = self.session.get(f"{self.base_url}{endpoint}", params=params)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            st.error(f"Erro na requisição: {e}")
            return None
    
    def post(self, endpoint: str, data: Dict):
        """POST request"""
        try:
            response = self.session.post(f"{self.base_url}{endpoint}", json=data)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            st.error(f"Erro na requisição: {e}")
            return None
    
    def patch(self, endpoint: str, data: Dict):
        """PATCH request"""
        try:
            response = self.session.patch(f"{self.base_url}{endpoint}", json=data)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            st.error(f"Erro na requisição: {e}")
            return None

# Instância global do cliente API
api = APIClient(API_BASE_URL)

# =================== AUTENTICAÇÃO ===================

def login_form():
    """Formulário de login"""
    st.subheader("🔐 Login")
    
    with st.form("login_form"):
        email = st.text_input("Email", placeholder="usuario@email.com")
        senha = st.text_input("Senha", type="password")
        col1, col2 = st.columns(2)
        
        with col1:
            login_btn = st.form_submit_button("Entrar", use_container_width=True)
        with col2:
            register_btn = st.form_submit_button("Cadastrar", use_container_width=True)
    
    if login_btn and email and senha:
        login_data = {"email": email, "senha": senha}
        response = api.post("/auth/login", login_data)
        
        if response:
            st.session_state.token = response["access_token"]
            st.session_state.user = response["user"]
            api.set_token(response["access_token"])
            st.success(f"Bem-vindo, {response['user']['nome']}!")
            st.rerun()
    
    if register_btn and email and senha:
        st.session_state.show_register = True
        st.rerun()

def register_form():
    """Formulário de cadastro"""
    st.subheader("📝 Cadastro")
    
    with st.form("register_form"):
        nome = st.text_input("Nome completo")
        email = st.text_input("Email")
        telefone = st.text_input("Telefone (opcional)")
        senha = st.text_input("Senha", type="password")
        confirmar_senha = st.text_input("Confirmar senha", type="password")
        
        col1, col2 = st.columns(2)
        with col1:
            register_btn = st.form_submit_button("Cadastrar", use_container_width=True)
        with col2:
            back_btn = st.form_submit_button("Voltar", use_container_width=True)
    
    if back_btn:
        st.session_state.show_register = False
        st.rerun()
    
    if register_btn:
        if senha != confirmar_senha:
            st.error("Senhas não coincidem!")
            return
        
        register_data = {
            "nome": nome,
            "email": email,
            "senha": senha,
            "telefone": telefone if telefone else None
        }
        
        response = api.post("/auth/registro", register_data)
        if response:
            st.success("Cadastro realizado com sucesso! Faça login.")
            st.session_state.show_register = False
            st.rerun()

def logout():
    """Função de logout"""
    for key in ["token", "user", "carrinho"]:
        if key in st.session_state:
            del st.session_state[key]
    api.clear_token()
    st.rerun()

# =================== FUNÇÕES AUXILIARES ===================

def formatar_preco(preco: float) -> str:
    """Formata preço para exibição brasileira"""
    try:
        if preco is None:
            return "R$ 0,00"
        valor_formatado = f"{float(preco):.2f}".replace(".", ",")
        return f"R$ {valor_formatado}"
    except:
        return "R$ 0,00"

def get_preco_por_tamanho(produto: Dict, tamanho: str) -> float:
    """Obtém preço do produto por tamanho"""
    preco_map = {
        "P": produto.get("preco_p"),
        "M": produto.get("preco_m"), 
        "G": produto.get("preco_g")
    }
    return preco_map.get(tamanho, 0.0)

def inicializar_carrinho():
    """Inicializa carrinho se não existir"""
    if "carrinho" not in st.session_state:
        st.session_state.carrinho = []

def adicionar_ao_carrinho(produto: Dict, tamanho: str, quantidade: int, personalizacoes: Dict = None):
    """Adiciona item ao carrinho"""
    inicializar_carrinho()
    
    preco_unitario = get_preco_por_tamanho(produto, tamanho)
    
    item = {
        "produto_id": produto["id"],
        "nome": produto["nome"],
        "tamanho": tamanho,
        "quantidade": quantidade,
        "preco_unitario": preco_unitario,
        "subtotal": preco_unitario * quantidade,
        "personalizacoes": personalizacoes or {}
    }
    
    st.session_state.carrinho.append(item)

def calcular_total_carrinho() -> float:
    """Calcula total do carrinho"""
    if "carrinho" not in st.session_state:
        return 0.0
    return sum(item["subtotal"] for item in st.session_state.carrinho)

# =================== TELA PÚBLICA ===================

def tela_publica():
    """Cardápio público (sem login necessário)"""
    st.title("☕ Coffee Shop - Cardápio")
    st.write("Conheça nossos produtos! Faça login para fazer pedidos.")
    
    # Buscar categorias e produtos
    categorias = api.get("/categorias")
    produtos = api.get("/produtos")
    
    if not categorias or not produtos:
        st.error("Erro ao carregar dados. Verifique se a API está rodando.")
        return
    
    # Filtro por categoria
    categoria_nomes = ["Todas"] + [cat["nome"] for cat in categorias]
    categoria_selecionada = st.selectbox("Filtrar por categoria:", categoria_nomes)
    
    # Filtrar produtos
    if categoria_selecionada != "Todas":
        categoria_id = next(cat["id"] for cat in categorias if cat["nome"] == categoria_selecionada)
        produtos_filtrados = [p for p in produtos if p["categoria_id"] == categoria_id]
    else:
        produtos_filtrados = produtos
    
    # Exibir produtos em grid
    cols = st.columns(3)
    for i, produto in enumerate(produtos_filtrados):
        with cols[i % 3]:
            st.subheader(produto["nome"])
            if produto.get("descricao"):
                st.write(produto["descricao"])
            
            # Preços por tamanho
            precos = []

            if produto.get("preco_p"):
                precos.append(f"P: {formatar_preco(produto['preco_p'])}")
            if produto.get("preco_m"):
                precos.append(f"M: {formatar_preco(produto['preco_m'])}")
            if produto.get("preco_g"):
                precos.append(f"G: {formatar_preco(produto['preco_g'])}")

            if precos:
                st.text(" | ".join(precos))  
            else:
                st.text("Preços não disponíveis")
            if produto.get("ingredientes"):
                st.caption(f"Ingredientes: {produto['ingredientes']}")
            
            st.divider()

# =================== TELA CLIENTE ===================

def tela_cliente():
    """Interface para clientes"""
    tab1, tab2, tab3 = st.tabs(["🛍️ Cardápio", "🛒 Carrinho", "📋 Meus Pedidos"])
    
    with tab1:
        cardapio_cliente()
    
    with tab2:
        carrinho_cliente()
    
    with tab3:
        meus_pedidos_cliente()

def cardapio_cliente():
    """Cardápio para clientes logados"""
    st.subheader("🛍️ Cardápio")
    
    categorias = api.get("/categorias")
    produtos = api.get("/produtos")
    
    if not categorias or not produtos:
        st.error("Erro ao carregar produtos")
        return
    
    # Filtro por categoria
    categoria_nomes = ["Todas"] + [cat["nome"] for cat in categorias]
    categoria_selecionada = st.selectbox("Categoria:", categoria_nomes)
    
    # Filtrar produtos
    if categoria_selecionada != "Todas":
        categoria_id = next(cat["id"] for cat in categorias if cat["nome"] == categoria_selecionada)
        produtos_filtrados = [p for p in produtos if p["categoria_id"] == categoria_id]
    else:
        produtos_filtrados = produtos
    
    # Grid de produtos
    cols = st.columns(2)
    for i, produto in enumerate(produtos_filtrados):
        with cols[i % 2]:
            with st.container():
                st.subheader(produto["nome"])
                if produto.get("descricao"):
                    st.write(produto["descricao"])
                
                # Seleção de tamanho e quantidade
                col1, col2 = st.columns(2)
                
                with col1:
                    tamanhos_disponiveis = []
                    if produto.get("preco_p"):
                        tamanhos_disponiveis.append("P")
                    if produto.get("preco_m"):
                        tamanhos_disponiveis.append("M")
                    if produto.get("preco_g"):
                        tamanhos_disponiveis.append("G")
                    
                    tamanho = st.selectbox(
                        "Tamanho:",
                        tamanhos_disponiveis,
                        key=f"tamanho_{produto['id']}"
                    )
                
                with col2:
                    quantidade = st.number_input(
                        "Quantidade:",
                        min_value=1,
                        value=1,
                        key=f"qtd_{produto['id']}"
                    )
                
                # Preço
                preco = get_preco_por_tamanho(produto, tamanho)
                st.write(f"**Preço:** {formatar_preco(preco)} cada")
                st.write(f"**Subtotal:** {formatar_preco(preco * quantidade)}")
                
                # Botão adicionar
                if st.button(
                    f"Adicionar ao Carrinho",
                    key=f"add_{produto['id']}",
                    use_container_width=True
                ):
                    adicionar_ao_carrinho(produto, tamanho, quantidade)
                    st.success(f"{produto['nome']} adicionado ao carrinho!")
                    st.rerun()
                
                st.divider()

def carrinho_cliente():
    """Carrinho de compras"""
    st.subheader("🛒 Carrinho")
    
    inicializar_carrinho()
    
    if not st.session_state.carrinho:
        st.info("Seu carrinho está vazio. Adicione produtos do cardápio!")
        return
    
    # Listar itens do carrinho
    for i, item in enumerate(st.session_state.carrinho):
        col1, col2, col3, col4 = st.columns([3, 1, 1, 1])
        
        with col1:
            st.write(f"**{item['nome']}** (Tamanho {item['tamanho']})")
        
        with col2:
            st.write(f"Qtd: {item['quantidade']}")
        
        with col3:
            st.write(formatar_preco(item['subtotal']))
        
        with col4:
            if st.button("🗑️", key=f"remove_{i}"):
                st.session_state.carrinho.pop(i)
                st.rerun()
    
    st.divider()
    
    # Total
    total = calcular_total_carrinho()
    st.subheader(f"Total: {formatar_preco(total)}")
    
    # Opções de entrega
    col1, col2 = st.columns(2)
    
    with col1:
        tipo_entrega = st.selectbox(
            "Tipo de entrega:",
            ["balcao", "mesa", "delivery"],
            format_func=lambda x: {
                "balcao": "🏪 Retirar no Balcão",
                "mesa": "🪑 Servir na Mesa", 
                "delivery": "🚴 Delivery"
            }[x]
        )
    
    with col2:
        if tipo_entrega == "mesa":
            mesa_numero = st.number_input("Número da mesa:", min_value=1, value=1)
        elif tipo_entrega == "delivery":
            endereco = st.text_input("Endereço de entrega:")
    
    # Observações
    observacoes = st.text_area("Observações (opcional):")
    
    # Finalizar pedido
    if st.button("🛍️ Finalizar Pedido", use_container_width=True):
        if not st.session_state.carrinho:
            st.error("Carrinho vazio!")
            return
        
        # Preparar dados do pedido
        pedido_data = {
            "tipo_entrega": tipo_entrega,
            "observacoes": observacoes if observacoes else None,
            "itens": [
                {
                    "produto_id": item["produto_id"],
                    "quantidade": item["quantidade"],
                    "tamanho": item["tamanho"],
                    "personalizacoes": item["personalizacoes"]
                }
                for item in st.session_state.carrinho
            ]
        }
        
        # Adicionar campos específicos
        if tipo_entrega == "mesa":
            pedido_data["mesa_numero"] = mesa_numero
        elif tipo_entrega == "delivery":
            if not endereco:
                st.error("Endereço é obrigatório para delivery!")
                return
            pedido_data["endereco_entrega"] = endereco
        
        # Enviar pedido
        response = api.post("/pedidos", pedido_data)
        if response:
            st.success(f"Pedido {response['numero_pedido']} criado com sucesso!")
            st.session_state.carrinho = []  # Limpar carrinho
            st.rerun()

def meus_pedidos_cliente():
    """Histórico de pedidos do cliente"""
    st.subheader("📋 Meus Pedidos")
    
    pedidos = api.get("/pedidos/meus")
    
    if not pedidos:
        st.info("Você ainda não fez nenhum pedido.")
        return
    
    for pedido in pedidos:
        with st.expander(
            f"Pedido {pedido['numero_pedido']} - {pedido['status'].title()} - {formatar_preco(pedido['total'])}"
        ):
            col1, col2 = st.columns(2)
            
            with col1:
                st.write(f"**Data:** {datetime.fromisoformat(pedido['data_pedido']).strftime('%d/%m/%Y %H:%M')}")
                st.write(f"**Status:** {pedido['status'].title()}")
                st.write(f"**Tipo:** {pedido['tipo_entrega'].title()}")
                
                if pedido.get('mesa_numero'):
                    st.write(f"**Mesa:** {pedido['mesa_numero']}")
                
                if pedido.get('tempo_estimado'):
                    st.write(f"**Tempo estimado:** {pedido['tempo_estimado']} min")
            
            with col2:
                st.write(f"**Subtotal:** {formatar_preco(pedido['subtotal'])}")
                if pedido.get('taxa_entrega', 0) > 0:
                    st.write(f"**Taxa de entrega:** {formatar_preco(pedido['taxa_entrega'])}")
                st.write(f"**Total:** {formatar_preco(pedido['total'])}")
            
            if pedido.get('observacoes'):
                st.write(f"**Observações:** {pedido['observacoes']}")
            
            # Itens do pedido
            st.write("**Itens:**")
            for item in pedido['itens']:
                st.write(f"• {item['quantidade']}x {item['produto']['nome']} ({item['tamanho']}) - {formatar_preco(item['subtotal'])}")

# =================== TELA STAFF ===================

def tela_staff():
    """Interface para funcionários"""
    tab1, tab2 = st.tabs(["📋 Pedidos Ativos", "📊 Dashboard"])
    
    with tab1:
        gerenciar_pedidos()
    
    with tab2:
        dashboard_staff()

def gerenciar_pedidos():
    """Gerenciamento de pedidos para staff"""
    st.subheader("📋 Gerenciar Pedidos")
    
    # Filtros
    col1, col2 = st.columns(2)
    
    with col1:
        status_filtro = st.selectbox(
            "Filtrar por status:",
            ["Todos", "pendente", "preparando", "pronto", "entregue"],
            format_func=lambda x: x.title() if x != "Todos" else x
        )
    
    with col2:
        if st.button("🔄 Atualizar", use_container_width=True):
            st.rerun()
    
    # Buscar pedidos
    params = {"status": status_filtro} if status_filtro != "Todos" else None
    pedidos = api.get("/admin/pedidos", params)
    
    if not pedidos:
        st.info("Nenhum pedido encontrado.")
        return
    
    # Exibir pedidos
    for pedido in pedidos:
        with st.container():
            col1, col2, col3, col4 = st.columns([2, 2, 2, 2])
            
            with col1:
                st.write(f"**{pedido['numero_pedido']}**")
                st.write(f"Cliente: {pedido['cliente']['nome']}")
                st.write(f"Total: {formatar_preco(pedido['total'])}")
            
            with col2:
                st.write(f"Status: **{pedido['status'].title()}**")
                st.write(f"Tipo: {pedido['tipo_entrega'].title()}")
                if pedido.get('mesa_numero'):
                    st.write(f"Mesa: {pedido['mesa_numero']}")
            
            with col3:
                tempo_pedido = datetime.fromisoformat(pedido['data_pedido'])
                st.write(f"Pedido: {tempo_pedido.strftime('%H:%M')}")
                st.write(f"Estimativa: {pedido['tempo_estimado']} min")
                
                # Itens resumidos
                total_itens = sum(item['quantidade'] for item in pedido['itens'])
                st.write(f"Itens: {total_itens}")
            
            with col4:
                # Botões de status
                status_atual = pedido['status']
                
                if status_atual == "pendente":
                    if st.button("▶️ Preparar", key=f"prep_{pedido['id']}"):
                        atualizar_status_pedido(pedido['id'], "preparando")
                        st.rerun()
                
                elif status_atual == "preparando":
                    if st.button("✅ Pronto", key=f"pronto_{pedido['id']}"):
                        atualizar_status_pedido(pedido['id'], "pronto")
                        st.rerun()
                
                elif status_atual == "pronto":
                    if st.button("🚀 Entregar", key=f"entregar_{pedido['id']}"):
                        atualizar_status_pedido(pedido['id'], "entregue")
                        st.rerun()
                
                # Botão cancelar (sempre disponível)
                if status_atual not in ["entregue", "cancelado"]:
                    if st.button("❌", key=f"cancel_{pedido['id']}", help="Cancelar"):
                        atualizar_status_pedido(pedido['id'], "cancelado")
                        st.rerun()
            
            # Detalhes expandíveis
            with st.expander(f"Detalhes do pedido {pedido['numero_pedido']}"):
                for item in pedido['itens']:
                    st.write(f"• {item['quantidade']}x {item['produto']['nome']} ({item['tamanho']})")
                
                if pedido.get('observacoes'):
                    st.write(f"**Observações:** {pedido['observacoes']}")
            
            st.divider()

def atualizar_status_pedido(pedido_id: int, novo_status: str):
    """Atualiza status do pedido usando query parameters"""
    try:
        # URL com query parameter (igual ao Swagger)
        url = f"{api.base_url}/pedidos/{pedido_id}/status?novo_status={novo_status}"
        
        response = api.session.patch(url)
        
        if response.status_code == 200:
            st.success(f"Status atualizado para: {novo_status.title()}")
            return True
        else:
            st.error(f"Erro {response.status_code}: {response.text}")
            return False
            
    except Exception as e:
        st.error(f"Erro na atualização: {e}")
        return False
    
def dashboard_staff():
    """Dashboard para funcionários"""
    st.subheader("📊 Dashboard do Dia")
    
    dashboard_data = api.get("/admin/dashboard")
    
    if not dashboard_data:
        st.error("Erro ao carregar dashboard")
        return
    
    # Métricas principais
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.metric(
            "Pedidos Hoje",
            dashboard_data.get("pedidos_hoje", 0)
        )
    
    with col2:
        st.metric(
            "Vendas Hoje",
            formatar_preco(dashboard_data.get("vendas_hoje", 0))
        )
    
    with col3:
        st.metric(
            "Ticket Médio",
            formatar_preco(dashboard_data.get("ticket_medio", 0))
        )
    
    # Gráficos
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("🏆 Produtos Mais Vendidos")
        produtos_top = dashboard_data.get("produtos_top", [])
        if produtos_top:
            df_produtos = pd.DataFrame(produtos_top)
            st.bar_chart(df_produtos.set_index("nome")["quantidade"])
        else:
            st.info("Nenhuma venda hoje")
    
    with col2:
        st.subheader("📈 Status dos Pedidos")
        status_pedidos = dashboard_data.get("status_pedidos", {})
        if status_pedidos:
            df_status = pd.DataFrame(
                list(status_pedidos.items()),
                columns=["Status", "Quantidade"]
            )
            st.bar_chart(df_status.set_index("Status")["Quantidade"])
        else:
            st.info("Nenhum pedido hoje")

# =================== TELA ADMIN ===================

def tela_admin():
    """Interface para administradores"""
    tab1, tab2, tab3 = st.tabs(["📊 Dashboard Completo", "🛍️ Produtos", "👥 Usuários"])
    
    with tab1:
        dashboard_admin()
    
    with tab2:
        st.subheader("🛍️ Gestão de Produtos")
        st.info("Em desenvolvimento - Adicionar/editar produtos e categorias")
    
    with tab3:
        st.subheader("👥 Gestão de Usuários")
        st.info("Em desenvolvimento - Gerenciar funcionários e clientes")

def dashboard_admin():
    """Dashboard completo para admin"""
    st.subheader("📊 Dashboard Administrativo")
    
    # Reutilizar dashboard do staff com mais detalhes
    dashboard_staff()
    
    st.divider()
    
    # Seção adicional para relatórios
    st.subheader("📈 Relatórios Avançados")
    
    col1, col2 = st.columns(2)
    
    with col1:
        data_inicio = st.date_input("Data início:", value=date.today())
    
    with col2:
        data_fim = st.date_input("Data fim:", value=date.today())
    
    if st.button("Gerar Relatório"):
        st.info("Em desenvolvimento - Relatórios por período")

# =================== MAIN APP ===================

def main():
    """Aplicação principal"""
    
   # CSS customizado
    st.markdown("""
    <style>
    .stApp {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    }
    .main > div {
        background: white;
        border-radius: 10px;
        padding: 2rem;
        margin: 1rem 0;
    }
    </style>
    """, unsafe_allow_html=True)
    
    # Verificar se está logado
    if "token" not in st.session_state:
        # Não logado - mostrar opções públicas
        st.sidebar.title("☕ Coffee Shop")
        st.sidebar.write("---")
        
        opcao = st.sidebar.selectbox(
            "Navegação:",
            ["Cardápio Público", "Login"]
        )
        
        if opcao == "Cardápio Público":
            tela_publica()
        else:
            if st.session_state.get("show_register", False):
                register_form()
            else:
                login_form()
    
    else:
        # Logado - verificar tipo de usuário
        user = st.session_state.user
        
        # Sidebar com informações do usuário
        st.sidebar.title("☕ Coffee Shop")
        st.sidebar.write(f"👋 Olá, {user['nome']}")
        st.sidebar.write(f"Tipo: {user['tipo'].title()}")
        st.sidebar.write("---")
        
        # Navegação baseada no tipo de usuário
        if user['tipo'] == 'cliente':
            tela_cliente()
        elif user['tipo'] == 'funcionario':
            tela_staff()
        elif user['tipo'] == 'admin':
            tela_admin()
        
        # Botão de logout
        st.sidebar.write("---")
        if st.sidebar.button("🚪 Sair", use_container_width=True):
            logout()

if __name__ == "__main__":
    # Configurar token se já estiver salvo
    if "token" in st.session_state:
        api.set_token(st.session_state.token)
    
    main()