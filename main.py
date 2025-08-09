# Coffee Shop API - Versão Simplificada para Produção
# Stack: FastAPI + PostgreSQL + SQLAlchemy (híbrido ORM + SQL)

from fastapi import FastAPI, HTTPException, Depends, Query
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import create_engine, Column, Integer, String, Float, DateTime, Boolean, ForeignKey, Text, Enum, text
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, Session, relationship
from sqlalchemy.sql import func
from pydantic import BaseModel, EmailStr
from typing import List, Optional, Dict, Any
from datetime import datetime, timedelta, date
from passlib.context import CryptContext
import jwt
import enum
import json
import logging
from sqlalchemy.orm import joinedload

# =================== CONFIGURAÇÃO ===================

# Coffee Shop API - Versão com Segurança de Credenciais
import os
from dotenv import load_dotenv

# Carregar variáveis de ambiente
load_dotenv()

# Database - SEGURO com variáveis de ambiente
DATABASE_URL = os.getenv(
    "DATABASE_URL", 
    "postgresql://enterprisedb:password@localhost:5444/coffee_shop"
)

# Se não encontrar variável, usar fallback
if DATABASE_URL == "postgresql://enterprisedb:password@localhost:5444/coffee_shop":
    print("⚠️  ATENÇÃO: Usando configuração padrão. Configure o arquivo .env para produção!")

engine = create_engine(DATABASE_URL, echo=True)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

# Logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# =================== ENUMS ===================

class StatusPedido(enum.Enum):
    PENDENTE = "pendente"
    PREPARANDO = "preparando"
    PRONTO = "pronto"
    ENTREGUE = "entregue"
    CANCELADO = "cancelado"

class TamanhoBebida(enum.Enum):
    P = "P"
    M = "M"
    G = "G"

class TipoEntrega(enum.Enum):
    BALCAO = "balcao"
    MESA = "mesa"
    DELIVERY = "delivery"

class TipoUsuario(enum.Enum):
    CLIENTE = "cliente"
    FUNCIONARIO = "funcionario"
    ADMIN = "admin"

# =================== MODELOS DO BANCO (ESSENCIAL) ===================

class Usuario(Base):
    __tablename__ = "usuarios"
    
    id = Column(Integer, primary_key=True, index=True)
    nome = Column(String(100), nullable=False)
    email = Column(String(150), unique=True, index=True, nullable=False)
    senha_hash = Column(String(255), nullable=False)
    telefone = Column(String(20), nullable=True)
    tipo = Column(Enum(TipoUsuario), default=TipoUsuario.CLIENTE, nullable=False)
    ativo = Column(Boolean, default=True, nullable=False)
    data_criacao = Column(DateTime, default=func.now(), nullable=False)
    
    # Relacionamentos
    pedidos = relationship("Pedido", back_populates="cliente")

class Categoria(Base):
    __tablename__ = "categorias"
    
    id = Column(Integer, primary_key=True, index=True)
    nome = Column(String(50), unique=True, nullable=False)
    descricao = Column(Text, nullable=True)
    ativo = Column(Boolean, default=True, nullable=False)
    data_criacao = Column(DateTime, default=func.now(), nullable=False)
    
    # Relacionamentos
    produtos = relationship("Produto", back_populates="categoria")

class Produto(Base):
    __tablename__ = "produtos"
    
    id = Column(Integer, primary_key=True, index=True)
    nome = Column(String(100), nullable=False)
    descricao = Column(Text, nullable=True)
    categoria_id = Column(Integer, ForeignKey("categorias.id"), nullable=False)
    
    # Preços por tamanho
    preco_p = Column(Float, nullable=True)
    preco_m = Column(Float, nullable=True) 
    preco_g = Column(Float, nullable=True)
    
    disponivel = Column(Boolean, default=True, nullable=False)
    imagem_url = Column(String(500), nullable=True)
    ingredientes = Column(Text, nullable=True)
    calorias = Column(String(50), nullable=True)
    
    # Estatísticas
    total_vendas = Column(Integer, default=0, nullable=False)
    data_criacao = Column(DateTime, default=func.now(), nullable=False)
    
    # Relacionamentos
    categoria = relationship("Categoria", back_populates="produtos")
    itens_pedido = relationship("ItemPedido", back_populates="produto")

class Pedido(Base):
    __tablename__ = "pedidos"
    
    id = Column(Integer, primary_key=True, index=True)
    numero_pedido = Column(String(20), unique=True, nullable=False)
    cliente_id = Column(Integer, ForeignKey("usuarios.id"), nullable=False)
    
    status = Column(Enum(StatusPedido), default=StatusPedido.PENDENTE, nullable=False)
    tipo_entrega = Column(Enum(TipoEntrega), default=TipoEntrega.BALCAO, nullable=False)
    
    # Valores
    subtotal = Column(Float, default=0.0, nullable=False)
    taxa_entrega = Column(Float, default=0.0, nullable=False)
    total = Column(Float, default=0.0, nullable=False)
    
    # Detalhes
    mesa_numero = Column(Integer, nullable=True)
    endereco_entrega = Column(Text, nullable=True)
    observacoes = Column(Text, nullable=True)
    tempo_estimado = Column(Integer, default=15, nullable=False)
    
    # Timestamps
    data_pedido = Column(DateTime, default=func.now(), nullable=False)
    data_entrega = Column(DateTime, nullable=True)
    
    # Relacionamentos
    cliente = relationship("Usuario", back_populates="pedidos")
    itens = relationship("ItemPedido", back_populates="pedido")

class ItemPedido(Base):
    __tablename__ = "itens_pedido"
    
    id = Column(Integer, primary_key=True, index=True)
    pedido_id = Column(Integer, ForeignKey("pedidos.id"), nullable=False)
    produto_id = Column(Integer, ForeignKey("produtos.id"), nullable=False)
    
    quantidade = Column(Integer, default=1, nullable=False)
    tamanho = Column(Enum(TamanhoBebida), nullable=True)
    preco_unitario = Column(Float, nullable=False)
    subtotal = Column(Float, default=0.0, nullable=False)
    personalizacoes = Column(Text, nullable=True)
    
    # Relacionamentos
    pedido = relationship("Pedido", back_populates="itens")
    produto = relationship("Produto", back_populates="itens_pedido")

# =================== SCHEMAS PYDANTIC (SIMPLIFICADOS) ===================

class UsuarioCreate(BaseModel):
    nome: str
    email: EmailStr
    senha: str
    telefone: Optional[str] = None

class UsuarioResponse(BaseModel):
    id: int
    nome: str
    email: str
    telefone: Optional[str] = None
    tipo: TipoUsuario
    ativo: bool
    data_criacao: datetime
    
    class Config:
        from_attributes = True

class UsuarioLogin(BaseModel):
    email: EmailStr
    senha: str

class CategoriaResponse(BaseModel):
    id: int
    nome: str
    descricao: Optional[str] = None
    
    class Config:
        from_attributes = True

class ProdutoResponse(BaseModel):
    id: int
    nome: str
    descricao: Optional[str] = None
    categoria_id: int
    preco_p: Optional[float] = None
    preco_m: Optional[float] = None
    preco_g: Optional[float] = None
    disponivel: bool
    imagem_url: Optional[str] = None
    ingredientes: Optional[str] = None
    calorias: Optional[str] = None
    total_vendas: int = 0
    categoria: CategoriaResponse
    
    class Config:
        from_attributes = True

class ItemPedidoCreate(BaseModel):
    produto_id: int
    quantidade: int = 1
    tamanho: TamanhoBebida
    personalizacoes: Optional[Dict[str, str]] = {}

class ItemPedidoResponse(BaseModel):
    id: int
    produto_id: int
    quantidade: int
    tamanho: TamanhoBebida
    preco_unitario: float
    subtotal: float
    personalizacoes: Optional[str] = None
    produto: ProdutoResponse
    
    class Config:
        from_attributes = True

class PedidoCreate(BaseModel):
    tipo_entrega: TipoEntrega = TipoEntrega.BALCAO
    mesa_numero: Optional[int] = None
    endereco_entrega: Optional[str] = None
    observacoes: Optional[str] = None
    itens: List[ItemPedidoCreate]

class PedidoResponse(BaseModel):
    id: int
    numero_pedido: str
    status: StatusPedido
    tipo_entrega: TipoEntrega
    subtotal: float
    taxa_entrega: float
    total: float
    mesa_numero: Optional[int] = None
    endereco_entrega: Optional[str] = None
    observacoes: Optional[str] = None
    tempo_estimado: int
    data_pedido: datetime
    data_entrega: Optional[datetime] = None
    cliente: UsuarioResponse
    itens: List[ItemPedidoResponse]
    
    class Config:
        from_attributes = True

# =================== CONFIGURAÇÃO DA API ===================

app = FastAPI(
    title="Coffee Shop API",
    description="API para cafeteria com Streamlit + Power BI",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# JWT
SECRET_KEY = "coffee_shop_secret_2025"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 480

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
security = HTTPBearer()

# =================== UTILITÁRIOS ===================

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def hash_password(password: str) -> str:
    return pwd_context.hash(password)

def verify_password(plain_password: str, hashed_password: str) -> bool:
    return pwd_context.verify(plain_password, hashed_password)

def create_access_token(data: dict):
    to_encode = data.copy()
    expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)

def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security), db: Session = Depends(get_db)):
    try:
        payload = jwt.decode(credentials.credentials, SECRET_KEY, algorithms=[ALGORITHM])
        email: str = payload.get("sub")
        if email is None:
            raise HTTPException(status_code=401, detail="Token inválido")
    except jwt.PyJWTError:
        raise HTTPException(status_code=401, detail="Token inválido")
    
    user = db.query(Usuario).filter(Usuario.email == email).first()
    if user is None:
        raise HTTPException(status_code=401, detail="Usuário não encontrado")
    return user

def require_staff(current_user: Usuario = Depends(get_current_user)):
    if current_user.tipo == TipoUsuario.CLIENTE:
        raise HTTPException(status_code=403, detail="Acesso negado")
    return current_user

def gerar_numero_pedido() -> str:
    import random
    return f"CF{random.randint(100000, 999999)}"

# =================== QUERIES SQL OTIMIZADAS ===================

def get_dashboard_data(db: Session, data_inicio: date, data_fim: date) -> Dict:
    """Dashboard simplificado"""
    
    # Vendas de hoje
    vendas_query = text("""
        SELECT 
            COUNT(*) as pedidos_hoje,
            COALESCE(SUM(total), 0) as vendas_hoje,
            COALESCE(AVG(total), 0) as ticket_medio
        FROM pedidos 
        WHERE DATE(data_pedido) = CURRENT_DATE
        AND status != 'CANCELADO'
    """)
    
    vendas_result = db.execute(vendas_query).fetchone()
    
    # Produtos mais vendidos
    produtos_query = text("""
        SELECT 
            p.nome,
            SUM(ip.quantidade) as quantidade_vendida
        FROM itens_pedido ip
        JOIN produtos p ON p.id = ip.produto_id
        JOIN pedidos pe ON pe.id = ip.pedido_id
        WHERE DATE(pe.data_pedido) = CURRENT_DATE
        AND pe.status != 'CANCELADO'
        GROUP BY p.id, p.nome
        ORDER BY quantidade_vendida DESC
        LIMIT 5
    """)
    
    produtos_result = db.execute(produtos_query).fetchall()
    
    # Status dos pedidos
    status_query = text("""
        SELECT 
            status,
            COUNT(*) as quantidade
        FROM pedidos
        WHERE DATE(data_pedido) = CURRENT_DATE
        GROUP BY status
    """)
    
    status_result = db.execute(status_query).fetchall()
    
    # Organizar resultados
    produtos_top = [{"nome": row.nome, "quantidade": row.quantidade_vendida} for row in produtos_result]
    status_pedidos = {row.status: row.quantidade for row in status_result}
    
    return {
        "pedidos_hoje": int(vendas_result.pedidos_hoje) if vendas_result else 0,
        "vendas_hoje": float(vendas_result.vendas_hoje) if vendas_result else 0.0,
        "ticket_medio": float(vendas_result.ticket_medio) if vendas_result else 0.0,
        "produtos_top": produtos_top,
        "status_pedidos": status_pedidos
    }

# =================== ROTAS DE AUTENTICAÇÃO ===================

@app.post("/auth/registro", response_model=UsuarioResponse)
async def registrar_usuario(usuario: UsuarioCreate, db: Session = Depends(get_db)):
    # Verificar se email já existe
    if db.query(Usuario).filter(Usuario.email == usuario.email.lower()).first():
        raise HTTPException(status_code=400, detail="Email já cadastrado")
    
    # Criar usuário
    db_user = Usuario(
        nome=usuario.nome,
        email=usuario.email.lower(),
        telefone=usuario.telefone,
        senha_hash=hash_password(usuario.senha)
    )
    
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    
    logger.info(f"Usuário criado: {usuario.email}")
    return db_user

@app.post("/auth/login")
async def login(login_data: UsuarioLogin, db: Session = Depends(get_db)):
    user = db.query(Usuario).filter(
        Usuario.email == login_data.email.lower(),
        Usuario.ativo == True
    ).first()
    
    if not user or not verify_password(login_data.senha, user.senha_hash):
        raise HTTPException(status_code=401, detail="Email ou senha incorretos")
    
    access_token = create_access_token(data={"sub": user.email})
    
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "user": UsuarioResponse.from_orm(user)
    }

# =================== ROTAS DE PRODUTOS ===================

@app.get("/categorias", response_model=List[CategoriaResponse])
async def listar_categorias(db: Session = Depends(get_db)):
    return db.query(Categoria).filter(Categoria.ativo == True).all()

@app.get("/produtos", response_model=List[ProdutoResponse])
async def listar_produtos(categoria_id: Optional[int] = None, db: Session = Depends(get_db)):
    query = db.query(Produto).filter(Produto.disponivel == True)
    if categoria_id:
        query = query.filter(Produto.categoria_id == categoria_id)
    return query.all()

@app.get("/produtos/{produto_id}", response_model=ProdutoResponse)
async def obter_produto(produto_id: int, db: Session = Depends(get_db)):
    produto = db.query(Produto).filter(Produto.id == produto_id).first()
    if not produto:
        raise HTTPException(status_code=404, detail="Produto não encontrado")
    return produto

# =================== ROTAS DE PEDIDOS ===================

@app.post("/pedidos", response_model=PedidoResponse)
async def criar_pedido(pedido_data: PedidoCreate, current_user: Usuario = Depends(get_current_user), db: Session = Depends(get_db)):
    # Validações
    if pedido_data.tipo_entrega == TipoEntrega.MESA and not pedido_data.mesa_numero:
        raise HTTPException(status_code=400, detail="Número da mesa é obrigatório")
    
    if pedido_data.tipo_entrega == TipoEntrega.DELIVERY and not pedido_data.endereco_entrega:
        raise HTTPException(status_code=400, detail="Endereço é obrigatório para delivery")
    
    # Calcular valores
    taxa_entrega = 5.0 if pedido_data.tipo_entrega == TipoEntrega.DELIVERY else 0.0
    tempo_estimado = 30 if pedido_data.tipo_entrega == TipoEntrega.DELIVERY else 15
    
    # Criar pedido
    db_pedido = Pedido(
        numero_pedido=gerar_numero_pedido(),
        cliente_id=current_user.id,
        tipo_entrega=pedido_data.tipo_entrega,
        mesa_numero=pedido_data.mesa_numero,
        endereco_entrega=pedido_data.endereco_entrega,
        observacoes=pedido_data.observacoes,
        subtotal=0,
        taxa_entrega=taxa_entrega,
        total=0,
        tempo_estimado=tempo_estimado
    )
    
    db.add(db_pedido)
    db.flush()
    
    # Adicionar itens
    subtotal = 0
    for item_data in pedido_data.itens:
        produto = db.query(Produto).filter(Produto.id == item_data.produto_id).first()
        if not produto or not produto.disponivel:
            raise HTTPException(status_code=400, detail=f"Produto {item_data.produto_id} não disponível")
        
        # Determinar preço por tamanho
        preco_map = {
            TamanhoBebida.P: produto.preco_p,
            TamanhoBebida.M: produto.preco_m,
            TamanhoBebida.G: produto.preco_g
        }
        
        preco_unitario = preco_map.get(item_data.tamanho)
        if not preco_unitario:
            raise HTTPException(status_code=400, detail=f"Tamanho {item_data.tamanho.value} indisponível")
        
        item_subtotal = preco_unitario * item_data.quantidade
        subtotal += item_subtotal
        
        # Criar item
        db_item = ItemPedido(
            pedido_id=db_pedido.id,
            produto_id=item_data.produto_id,
            quantidade=item_data.quantidade,
            tamanho=item_data.tamanho,
            preco_unitario=preco_unitario,
            subtotal=item_subtotal,
            personalizacoes=json.dumps(item_data.personalizacoes) if item_data.personalizacoes else None
        )
        db.add(db_item)
        
        # Atualizar vendas do produto
        produto.total_vendas += item_data.quantidade
    
    # Finalizar pedido
    db_pedido.subtotal = subtotal
    db_pedido.total = subtotal + taxa_entrega
    
    db.commit()
    db.refresh(db_pedido)
    
    logger.info(f"Pedido criado: {db_pedido.numero_pedido}")
    return db_pedido

@app.get("/pedidos/meus", response_model=List[PedidoResponse])
async def meus_pedidos(current_user: Usuario = Depends(get_current_user), db: Session = Depends(get_db)):
    return db.query(Pedido).filter(Pedido.cliente_id == current_user.id).order_by(Pedido.data_pedido.desc()).all()

@app.get("/pedidos/{pedido_id}", response_model=PedidoResponse)
async def obter_pedido(pedido_id: int, current_user: Usuario = Depends(get_current_user), db: Session = Depends(get_db)):
    pedido = db.query(Pedido).filter(Pedido.id == pedido_id).first()
    if not pedido:
        raise HTTPException(status_code=404, detail="Pedido não encontrado")
    
    if current_user.tipo == TipoUsuario.CLIENTE and pedido.cliente_id != current_user.id:
        raise HTTPException(status_code=403, detail="Acesso negado")
    
    return pedido

@app.patch("/pedidos/{pedido_id}/status")
async def atualizar_status(pedido_id: int, novo_status: StatusPedido, current_user: Usuario = Depends(require_staff), db: Session = Depends(get_db)):
    pedido = db.query(Pedido).filter(Pedido.id == pedido_id).first()
    if not pedido:
        raise HTTPException(status_code=404, detail="Pedido não encontrado")
    
    pedido.status = novo_status
    if novo_status == StatusPedido.ENTREGUE:
        pedido.data_entrega = datetime.utcnow()
    
    db.commit()
    return {"message": "Status atualizado", "status": novo_status.value}

# =================== ROTAS ADMINISTRATIVAS ===================

@app.get("/admin/dashboard")
async def dashboard(data_inicio: Optional[date] = Query(default_factory=lambda: date.today()), current_user: Usuario = Depends(require_staff), db: Session = Depends(get_db)):
    data_fim = data_inicio  # Por enquanto só hoje
    return get_dashboard_data(db, data_inicio, data_fim)

@app.get("/admin/pedidos")
async def listar_pedidos_admin(status: Optional[StatusPedido] = None, current_user: Usuario = Depends(require_staff), db: Session = Depends(get_db)):
    from sqlalchemy.orm import joinedload
    
    query = db.query(Pedido).options(
        joinedload(Pedido.cliente),
        joinedload(Pedido.itens).joinedload(ItemPedido.produto).joinedload(Produto.categoria)
    )
    
    if status:
        query = query.filter(Pedido.status == status)
        
    return query.order_by(Pedido.data_pedido.desc()).limit(50).all()
# =================== ROTA PRINCIPAL ===================

@app.get("/")
async def root():
    return {
        "message": "Coffee Shop API",
        "version": "1.0.0",
        "status": "running",
        "docs": "/docs"
    }

@app.get("/health")
async def health_check():
    return {"status": "healthy", "timestamp": datetime.utcnow()}

# =================== INICIALIZAÇÃO ===================

if __name__ == "__main__":
    import uvicorn
    
    # Criar tabelas
    Base.metadata.create_all(bind=engine)
    
    print("🚀 Iniciando Coffee Shop API...")
    print("📖 Documentação: http://localhost:8080/docs")
    print("🔍 Redoc: http://localhost:8080/redoc")
    
    uvicorn.run(app, host="0.0.0.0", port=8080, reload=True)

# =================== DADOS INICIAIS (SQL) ===================
"""
-- Execute no PostgreSQL para popular o banco

-- 1. Categorias
INSERT INTO categorias (nome, descricao) VALUES 
('Cafés', 'Bebidas quentes à base de café'),
('Bebidas Geladas', 'Smoothies, sucos e frappés'),
('Lanches', 'Sanduíches e salgados'),
('Doces', 'Bolos, tortas e sobremesas');

-- 2. Produtos
INSERT INTO produtos (nome, descricao, categoria_id, preco_p, preco_m, preco_g, ingredientes, calorias, disponivel) VALUES 
('Espresso', 'Café espresso tradicional', 1, 3.50, 4.50, 5.50, 'Café arábica premium', 'P:5, M:5, G:5', true),
('Cappuccino', 'Café com leite vaporizado', 1, 5.50, 7.00, 8.50, 'Espresso, leite, espuma', 'P:120, M:180, G:240', true),
('Americano', 'Café espresso com água quente', 1, 4.00, 5.00, 6.00, 'Espresso, água filtrada', 'P:10, M:10, G:10', true),
('Café com Leite', 'Café com leite cremoso', 1, 4.50, 5.50, 6.50, 'Café, leite integral', 'P:80, M:120, G:160', true),

('Suco de Laranja', 'Suco natural de laranja', 2, 6.00, 8.00, 10.00, 'Laranja pera natural', 'P:80, M:120, G:160', true),
('Smoothie de Frutas', 'Smoothie cremoso com frutas', 2, 8.00, 10.00, 12.00, 'Frutas variadas, iogurte', 'P:150, M:200, G:250', true),
('Suco Verde', 'Suco detox com vegetais', 2, 7.00, 9.00, 11.00, 'Couve, maçã, gengibre', 'P:60, M:90, G:120', true),

('Sanduíche Natural', 'Sanduíche com ingredientes frescos', 3, 8.00, 10.00, 12.00, 'Pão integral, peito peru', 'P:250, M:350, G:450', true),
('Croissant', 'Croissant francês tradicional', 3, 4.50, 6.00, 7.50, 'Massa folhada, manteiga', 'P:180, M:240, G:300', true),

('Bolo de Chocolate', 'Fatia de bolo de chocolate', 4, 5.00, 6.50, 8.00, 'Chocolate belga, farinha', 'P:200, M:280, G:350', true),
('Cheesecake', 'Cheesecake com frutas vermelhas', 4, 6.00, 7.50, 9.00, 'Cream cheese, biscoito', 'P:180, M:250, G:320', true);

-- 3. Usuário admin
INSERT INTO usuarios (nome, email, senha_hash, tipo) VALUES 
('Admin', 'admin@coffee.com', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/lewdBNBkV/4Ib8UYW', 'admin');
-- Senha: admin123

-- 4. Alguns clientes de teste
INSERT INTO usuarios (nome, email, senha_hash, telefone, tipo) VALUES 
('João Silva', 'joao@email.com', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/lewdBNBkV/4Ib8UYW', '11999999999', 'cliente'),
('Maria Santos', 'maria@email.com', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/lewdBNBkV/4Ib8UYW', '11888888888', 'cliente');
-- Senha para todos: 123456

-- 5. Funcionário
INSERT INTO usuarios (nome, email, senha_hash, tipo) VALUES 
('Carlos Barista', 'carlos@coffee.com', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/lewdBNBkV/4Ib8UYW', 'funcionario');
-- Senha: 123456
"""

# =================== COMANDOS PARA EXECUTAR ===================
"""
# 1. Instalar dependências
pip install fastapi uvicorn sqlalchemy psycopg2-binary python-jose[cryptography] passlib[bcrypt] python-multipart

# 2. Configurar PostgreSQL
createdb coffee_shop

# 3. Executar API
python main.py

# 4. Testar
# - Acesse: http://localhost:8000/docs
# - Execute o SQL dos dados iniciais
# - Teste login: admin@coffee.com / admin123
# - Crie pedidos e veja funcionando!
"""