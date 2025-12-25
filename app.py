import pandas as pd

dados = {
    # Usando nomes de colunas "errados" para testar se seu código corrige
    'Nome do Cliente': [
        'JOAO DA SILVA  ',           # Testar trim e Title Case
        'Maria  Oliveira',           # Testar espaços duplos
        'CARLOS DUPLICADO (ANTIGO)', # Vai ser removido (duplicado antigo)
        'Carlos Duplicado (Novo)',   # Vai ficar (duplicado novo - keep='last')
        'Cliente Sem Telefone',      # Vai ser removido (dropna)
        'Ana Formatada',             # Caso perfeito
        'PEDRO CANCELADO',           # Testar status 'Cancelado'
        'LUCAS DA SILVA'             # Testar Cobrança (valor baixo e pendente)
    ],
    'E-mail Contato': [
        'joao@gmail.com',
        'maria.oliver@uol.com.br',
        'carlos@teste.com',
        'carlos.novo@teste.com',
        'email@errado.com',
        'ana@empresa.com',
        'pedro@nada.com',
        'lucas@silva.com'
    ],
    'Zap / Celular': [
        '(11) 99999-1111', # Testar formatação
        '21 98888-2222',   # Testar formatação
        '85999993333',     # Duplicado
        '85 99999-3333',   # Duplicado
        None,              # Nulo
        '5585988884444',   # Já formatado
        '41 97777-6666',   # Cancelado
        '11999998888'      # Cobrança
    ],
    'Valor Total R$': [
        'R$ 2.500,00', # String complexa
        150.50,        # Float puro
        100,           # Int
        'R$ 600,00',   # String para virar VIP (>500)
        5000,          # Int
        '1.200',       # String com ponto de milhar
        300,           # Int
        '50,00'        # String decimal br
    ],
    'Situação do Pedido': [
        'Pago e Aprovado',   # Vira 'Comprou'
        'Aguardando Boleto', # Vira 'Em Andamento'
        'Pendente',          # Vira 'Em Andamento'
        'Finalizado OK',     # Vira 'Comprou'
        'Pago',              # Vira 'Comprou'
        'Comprou',           # Mantém
        'Devolvido',         # Vira 'Cancelado'
        'Boleto Gerado'      # Vira 'Em Andamento'
    ]
}

df_teste = pd.DataFrame(dados)
df_teste.to_csv('teste_vendas.csv', index=False)
print("Arquivo 'teste_vendas.csv' criado com sucesso!")