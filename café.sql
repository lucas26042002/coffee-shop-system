-- 3. Usuário admin
INSERT INTO usuarios (nome, email, senha_hash, tipo) VALUES 
('Admin', 'admin@coffee.com', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/lewdBNBkV/4Ib8UYW', 'ADMIN');
-- Senha: admin123

-- 4. Alguns clientes de teste
INSERT INTO usuarios (nome, email, senha_hash, telefone, tipo) VALUES 
('João Silva', 'joao@email.com', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/lewdBNBkV/4Ib8UYW', '11999999999', 'CLIENTE'),
('Maria Santos', 'maria@email.com', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/lewdBNBkV/4Ib8UYW', '11888888888', 'CLIENTE');
-- Senha para todos: 123456

-- 5. Funcionário
INSERT INTO usuarios (nome, email, senha_hash, tipo) VALUES 
('Carlos Barista', 'carlos@coffee.com', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/lewdBNBkV/4Ib8UYW', 'FUNCIONARIO');
-- Senha: 123456

UPDATE produtos SET total_vendas = 0 WHERE total_vendas IS NULL;

SELECT id, nome, email, tipo, ativo FROM usuarios WHERE email = 'admin@coffee.com';

DELETE FROM usuarios WHERE email = 'admin@coffee.com';

-- Criar novo admin com hash correto para senha "admin123"
INSERT INTO usuarios (nome, email, senha_hash, tipo, ativo) VALUES 
('Admin', 'admin@coffee.com', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/lewdBNBkV/4Ib8UYW', 'ADMIN', true);

DELETE FROM usuarios;

-- Inserir com hashes corretos
INSERT INTO usuarios (nome, email, senha_hash, tipo, ativo) VALUES 
('Admin', 'admin@coffee.com', '$2b$12$UbdtWnwGwPAfM1H/ixA6Jeyt2MrLOey6777TPR0ZQnHs.63byEJou', 'ADMIN', true),
('João Silva', 'joao@email.com', '$2b$12$0Qqqn.Ci/jPVMMytdIVm7OoWVk3A.UahQVIC2fgAtboTotCFzdvhW', 'CLIENTE', true),
('Maria Santos', 'maria@email.com', '$2b$12$0Qqqn.Ci/jPVMMytdIVm7OoWVk3A.UahQVIC2fgAtboTotCFzdvhW', 'CLIENTE', true);

DELETE FROM usuarios;

-- Inserir com todos os campos
INSERT INTO usuarios (nome, email, senha_hash, tipo, ativo, data_criacao) VALUES 
('Admin', 'admin@coffee.com', '$2b$12$UbdtWnwGwPAfM1H/ixA6Jeyt2MrLOey6777TPR0ZQnHs.63byEJou', 'ADMIN', true, NOW()),
('João Silva', 'joao@email.com', '$2b$12$0Qqqn.Ci/jPVMMytdIVm7OoWVk3A.UahQVIC2fgAtboTotCFzdvhW', 'CLIENTE', true, NOW()),
('Maria Santos', 'maria@email.com', '$2b$12$0Qqqn.Ci/jPVMMytdIVm7OoWVk3A.UahQVIC2fgAtboTotCFzdvhW', 'CLIENTE', true, NOW());

SELECT nome, email, data_criacao FROM usuarios;