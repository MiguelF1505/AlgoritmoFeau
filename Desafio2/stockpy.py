"""
STOCKPY - Sistema de Gerenciamento de Estoque e Vendas
Desafio 2 - Lógica de Programação (Etapa 1 + Etapa 2, em um único arquivo)

Requer Python 3.10+ (usa match ... case). Somente biblioteca padrão.

Estruturas de dados (tudo em memória):
  produtos : lista de dicionários {codigo, nome, categoria, preco, qtd, minimo, vendidos}
  clientes : lista de dicionários {codigo, nome, email}
  vendas   : lista de dicionários {id, produto, cliente, qtd, valor, devolvida}
  totais   : dicionário com os acumuladores {faturamento, unidades, operacoes, proximo_id}
  matriz   : lista aninhada (linhas = clientes, colunas = produtos) gerada sob demanda

Adaptação da Etapa 2: o enunciado da Etapa 2 fala de livros, usuários e
empréstimos. Aqui, para evoluir o StockPy da Etapa 1, a correspondência é:
  livro -> produto | usuário -> cliente | empréstimo -> venda
  devolução -> devolução (estorno) de uma venda
  empréstimo ativo -> venda ainda não devolvida
"""

import math

# ---------------------------------------------------------------------------
# CONSTANTES
# ---------------------------------------------------------------------------
LIMITE_PRODUTOS = 100      # capacidade máxima de produtos cadastrados
LIMITE_CLIENTES = 100      # capacidade máxima de clientes cadastrados
LINHA = "=" * 36           # separador visual dos comprovantes


# ---------------------------------------------------------------------------
# UTILITÁRIOS DE ENTRADA / SAÍDA
# ---------------------------------------------------------------------------
def formatar_moeda(valor):
    """Converte um número em texto de moeda brasileira. Ex.: 1234.5 -> 'R$ 1.234,50'."""
    texto = f"{valor:,.2f}"
    texto = texto.replace(",", "X").replace(".", ",").replace("X", ".")
    return "R$ " + texto


def ler_texto_obrigatorio(mensagem):
    """Lê um texto e repete a pergunta enquanto ele estiver vazio. Retorna o texto."""
    while True:
        texto = input(mensagem).strip()
        if texto != "":
            return texto
        print("Erro: este campo é obrigatório.")


def ler_inteiro(mensagem, minimo=0, permitir_vazio=False):
    """
    Lê um número inteiro >= minimo, repetindo até a entrada ser válida.
    Se permitir_vazio for True, Enter em branco retorna None.
    """
    while True:
        texto = input(mensagem).strip()
        if texto == "" and permitir_vazio:
            return None
        try:
            valor = int(texto)
        except ValueError:
            print("Erro: informe um número inteiro válido.")
            continue
        if valor < minimo:
            print(f"Erro: o valor deve ser maior ou igual a {minimo}.")
        else:
            return valor


def ler_decimal(mensagem, permitir_vazio=False):
    """Lê um número decimal > 0 (aceita vírgula). Enter em branco retorna None se permitido."""
    while True:
        texto = input(mensagem).strip().replace(",", ".")
        if texto == "" and permitir_vazio:
            return None
        try:
            valor = float(texto)
        except ValueError:
            print("Erro: informe um número válido (ex.: 89,90).")
            continue
        if not math.isfinite(valor) or valor <= 0:
            print("Erro: o valor deve ser maior que zero.")
        else:
            return valor


def confirmar(mensagem):
    """Pergunta s/n e retorna True somente para 's'."""
    resposta = input(mensagem + " (s/n): ").strip().lower()
    return resposta == "s"


# ---------------------------------------------------------------------------
# BUSCAS
# ---------------------------------------------------------------------------
def buscar_produto(produtos, codigo):
    """Busca iterativa (for): retorna o dicionário do produto ou None."""
    for produto in produtos:
        if produto["codigo"] == codigo:
            return produto
    return None


def buscar_cliente(clientes, codigo):
    """Busca iterativa (for): retorna o dicionário do cliente ou None."""
    for cliente in clientes:
        if cliente["codigo"] == codigo:
            return cliente
    return None


def indice_por_codigo(lista, codigo):
    """Retorna a posição do registro com o código informado, ou -1 se não existir."""
    for i in range(len(lista)):
        if lista[i]["codigo"] == codigo:
            return i
    return -1


def buscar_produto_recursivo(produtos, codigo, indice=0):
    """
    Busca RECURSIVA de produto (sem for/while).
    Parâmetros: produtos (lista), codigo (procurado), indice (posição atual).
    Retorno: o dicionário do produto encontrado ou None.
    """
    if indice >= len(produtos):                  # caso-base 1: acabou a lista
        return None
    if produtos[indice]["codigo"] == codigo:     # caso-base 2: achou
        return produtos[indice]
    return buscar_produto_recursivo(produtos, codigo, indice + 1)   # chamada recursiva


# ---------------------------------------------------------------------------
# RECURSIVIDADE: SOMA
# ---------------------------------------------------------------------------
def somar_vendas_recursivo(valores, rastrear=False, nivel=0):
    """
    Soma RECURSIVA de uma lista numérica (quantidades de vendas).
    Parâmetros: valores (lista), rastrear (True imprime cada chamada), nivel (profundidade).
    Retorno: soma de todos os elementos.
    """
    recuo = "   " * nivel
    if rastrear:
        print(f"{recuo}chamada {nivel + 1}: valores = {valores}")
    if len(valores) == 0:                                   # caso-base: lista vazia soma 0
        if rastrear:
            print(f"{recuo}caso-base -> retorna 0")
        return 0
    resto = somar_vendas_recursivo(valores[1:], rastrear, nivel + 1)   # chamada recursiva
    total = valores[0] + resto                              # retorno acumulado
    if rastrear:
        print(f"{recuo}retorna {valores[0]} + {resto} = {total}")
    return total


# ---------------------------------------------------------------------------
# REGRAS DE ESTOQUE
# ---------------------------------------------------------------------------
def verificar_estoque(qtd, minimo):
    """Classifica o estoque. Retorna 'Sem estoque', 'Estoque baixo' ou 'Estoque adequado'."""
    if qtd == 0:
        return "Sem estoque"
    elif qtd > 0 and qtd <= minimo:
        return "Estoque baixo"
    else:
        return "Estoque adequado"


def contar_alertas(produtos):
    """Retorna quantos produtos estão com quantidade atual <= mínimo."""
    total = 0
    for produto in produtos:
        if produto["qtd"] <= produto["minimo"]:
            total += 1
    return total


def criar_produto(codigo, nome, categoria, preco, qtd, minimo):
    """Monta e retorna o registro (dicionário) de um produto, com vendidos = 0."""
    return {
        "codigo": codigo,
        "nome": nome,
        "categoria": categoria,
        "preco": preco,
        "qtd": qtd,
        "minimo": minimo,
        "vendidos": 0,
    }


# ---------------------------------------------------------------------------
# MENU
# ---------------------------------------------------------------------------
def exibir_menu():
    """Imprime o menu principal."""
    print("STOCKPY | MENU PRINCIPAL")
    print(" 1 - Cadastrar produto")
    print(" 2 - Cadastrar cliente")
    print(" 3 - Listar produtos")
    print(" 4 - Listar clientes")
    print(" 5 - Consultar produto")
    print(" 6 - Registrar entrada no estoque")
    print(" 7 - Registrar venda")
    print(" 8 - Realizar devolução de venda")
    print(" 9 - Consultar produtos com estoque baixo")
    print("10 - Consultar resumo de vendas")
    print("11 - Alterar cadastro de produto")
    print("12 - Alterar cadastro de cliente")
    print("13 - Excluir produto")
    print("14 - Excluir cliente")
    print("15 - Visualizar matriz de movimentação")
    print("16 - Consultar análise estatística")
    print("17 - Consultar ranking de produtos")
    print("18 - Realizar busca recursiva")
    print("19 - Consultar soma recursiva de vendas")
    print("20 - Gerar relatório consolidado")
    print("21 - Carregar dados de demonstração")
    print(" 0 - Encerrar aplicação")


# ---------------------------------------------------------------------------
# CADASTROS E LISTAGENS
# ---------------------------------------------------------------------------
def cadastrar_produto(produtos):
    """Cadastra um produto validando código único, nome, categoria, preço e quantidades."""
    print("--- CADASTRO DE PRODUTO ---")
    if len(produtos) >= LIMITE_PRODUTOS:
        print(f"Erro: limite de {LIMITE_PRODUTOS} produtos atingido.")
        return
    codigo = ler_inteiro("Código do produto: ", 1)
    if buscar_produto(produtos, codigo) is not None:
        print("Erro: já existe um produto com esse código. Cadastro cancelado.")
        return
    nome = ler_texto_obrigatorio("Nome do produto: ")
    categoria = ler_texto_obrigatorio("Categoria: ").title()
    preco = ler_decimal("Preço unitário (R$): ")
    qtd = ler_inteiro("Quantidade inicial em estoque: ", 0)
    minimo = ler_inteiro("Quantidade mínima desejada: ", 0)
    produtos.append(criar_produto(codigo, nome, categoria, preco, qtd, minimo))
    print("Produto cadastrado com sucesso!")


def cadastrar_cliente(clientes):
    """Cadastra um cliente validando código único e nome obrigatório."""
    print("--- CADASTRO DE CLIENTE ---")
    if len(clientes) >= LIMITE_CLIENTES:
        print(f"Erro: limite de {LIMITE_CLIENTES} clientes atingido.")
        return
    codigo = ler_inteiro("Código do cliente: ", 1)
    if buscar_cliente(clientes, codigo) is not None:
        print("Erro: já existe um cliente com esse código. Cadastro cancelado.")
        return
    nome = ler_texto_obrigatorio("Nome do cliente: ")
    email = input("E-mail (opcional): ").strip()
    clientes.append({"codigo": codigo, "nome": nome, "email": email})
    print("Cliente cadastrado com sucesso!")


def listar_produtos(produtos):
    """Lista todos os produtos com a situação do estoque."""
    if len(produtos) == 0:
        print("Nenhum produto cadastrado.")
        return
    print(f"{'Cód':<7}{'Produto':<22}{'Categoria':<14}{'Preço':>13}{'Qtd':>6}{'Mín':>6}  Situação")
    print("-" * 86)
    for p in produtos:
        situacao = verificar_estoque(p["qtd"], p["minimo"])
        print(f"{p['codigo']:<7}{p['nome'][:20]:<22}{p['categoria'][:12]:<14}"
              f"{formatar_moeda(p['preco']):>13}{p['qtd']:>6}{p['minimo']:>6}  {situacao}")


def listar_clientes(clientes):
    """Lista todos os clientes cadastrados."""
    if len(clientes) == 0:
        print("Nenhum cliente cadastrado.")
        return
    print(f"{'Cód':<7}{'Nome':<25}E-mail")
    print("-" * 55)
    for c in clientes:
        print(f"{c['codigo']:<7}{c['nome'][:23]:<25}{c['email']}")


def consultar_produto(produtos):
    """Consulta individual: pede o código e imprime todas as informações do produto."""
    codigo = ler_inteiro("Código do produto: ", 1)
    produto = buscar_produto(produtos, codigo)
    if produto is None:
        print("Produto não encontrado.")
        return
    print(LINHA)
    print("CONSULTA DE PRODUTO")
    print(LINHA)
    print(f"Código: {produto['codigo']}")
    print(f"Produto: {produto['nome']}")
    print(f"Categoria: {produto['categoria']}")
    print(f"Preço unitário: {formatar_moeda(produto['preco'])}")
    print(f"Quantidade atual: {produto['qtd']}")
    print(f"Estoque mínimo: {produto['minimo']}")
    print(f"Situação: {verificar_estoque(produto['qtd'], produto['minimo']).upper()}")
    print(f"Unidades vendidas: {produto['vendidos']}")
    print(LINHA)


# ---------------------------------------------------------------------------
# MOVIMENTAÇÕES: ENTRADA, VENDA, DEVOLUÇÃO
# ---------------------------------------------------------------------------
def registrar_entrada(produtos):
    """Registra entrada de mercadoria: soma a quantidade ao estoque e mostra o novo saldo."""
    codigo = ler_inteiro("Código do produto: ", 1)
    produto = buscar_produto(produtos, codigo)
    if produto is None:
        print("Produto não encontrado.")
        return
    adicionada = ler_inteiro("Quantidade recebida: ", 1)
    anterior = produto["qtd"]
    produto["qtd"] = anterior + adicionada
    print(f"Quantidade anterior: {anterior}")
    print(f"Quantidade adicionada: {adicionada}")
    print(f"Novo saldo: {produto['qtd']}")


def processar_venda(produto, cod_cliente, qtd, vendas, totais):
    """
    Efetiva uma venda já validada: baixa o estoque, atualiza os acumuladores
    e guarda o registro. Parâmetros: produto (dict), cod_cliente (int ou None),
    qtd (int), vendas (lista), totais (dict). Retorna o dicionário da venda.
    """
    valor = round(produto["preco"] * qtd, 2)
    produto["qtd"] -= qtd
    produto["vendidos"] += qtd
    totais["faturamento"] = round(totais["faturamento"] + valor, 2)
    totais["unidades"] += qtd
    totais["operacoes"] += 1
    venda = {
        "id": totais["proximo_id"],
        "produto": produto["codigo"],
        "cliente": cod_cliente,
        "qtd": qtd,
        "valor": valor,
        "devolvida": False,
    }
    totais["proximo_id"] += 1
    vendas.append(venda)
    return venda


def registrar_venda(produtos, clientes, vendas, totais):
    """Fluxo de venda: valida produto, quantidade e cliente (opcional), registra e imprime o comprovante."""
    codigo = ler_inteiro("Código do produto: ", 1)
    produto = buscar_produto(produtos, codigo)
    if produto is None:
        print("Produto não encontrado.")
        return
    print(f"{produto['nome']} - estoque disponível: {produto['qtd']}")
    qtd = ler_inteiro("Quantidade a vender: ", 1)
    if qtd > produto["qtd"]:
        print(f"Erro: estoque insuficiente. Disponível: {produto['qtd']}. Venda cancelada.")
        return
    cod_cliente = ler_inteiro("Código do cliente (Enter = venda avulsa): ", 1, True)
    if cod_cliente is not None and buscar_cliente(clientes, cod_cliente) is None:
        print("Erro: cliente não encontrado. Venda cancelada.")
        return
    venda = processar_venda(produto, cod_cliente, qtd, vendas, totais)
    print(LINHA)
    print("VENDA REALIZADA")
    print(LINHA)
    print(f"Venda nº: {venda['id']}")
    print(f"Produto: {produto['nome']}")
    if cod_cliente is not None:
        print(f"Cliente: {buscar_cliente(clientes, cod_cliente)['nome']}")
    print(f"Quantidade: {qtd}")
    print(f"Preço unitário: {formatar_moeda(produto['preco'])}")
    print(f"Valor total: {formatar_moeda(venda['valor'])}")
    print(f"Estoque restante: {produto['qtd']}")
    print(LINHA)
    if produto["qtd"] <= produto["minimo"]:
        print("ATENÇÃO: produto em situação de alerta de estoque.")


def registrar_devolucao(produtos, vendas, totais):
    """Devolve uma venda pelo número: devolve as unidades ao estoque e estorna os acumuladores."""
    numero = ler_inteiro("Número da venda a devolver: ", 1)
    venda = None
    for v in vendas:
        if v["id"] == numero:
            venda = v
    if venda is None:
        print("Devolução inexistente: não há venda com esse número.")
        return
    if venda["devolvida"]:
        print("Esta venda já foi devolvida anteriormente.")
        return
    produto = buscar_produto(produtos, venda["produto"])
    produto["qtd"] += venda["qtd"]
    produto["vendidos"] -= venda["qtd"]
    totais["faturamento"] = round(totais["faturamento"] - venda["valor"], 2)
    totais["unidades"] -= venda["qtd"]
    totais["operacoes"] -= 1
    venda["devolvida"] = True
    print(f"Venda nº {numero} devolvida: {venda['qtd']} un. de {produto['nome']} "
          f"voltaram ao estoque (saldo {produto['qtd']}).")


# ---------------------------------------------------------------------------
# RELATÓRIOS DA ETAPA 1
# ---------------------------------------------------------------------------
def listar_estoque_baixo(produtos):
    """Relatório de produtos com quantidade atual <= mínima (inclui os sem estoque)."""
    encontrou = False
    for p in produtos:
        if p["qtd"] <= p["minimo"]:
            if not encontrou:
                print(f"{'Cód':<7}{'Produto':<24}{'Atual':>6}{'Mínimo':>8}  Situação")
                print("-" * 60)
                encontrou = True
            situacao = "SEM ESTOQUE" if p["qtd"] == 0 else "Estoque baixo"
            print(f"{p['codigo']:<7}{p['nome'][:22]:<24}{p['qtd']:>6}{p['minimo']:>8}  {situacao}")
    if not encontrou:
        print("Não existem produtos em situação de alerta.")


def resumo_vendas(produtos, totais):
    """Indicadores comerciais: produtos, vendas, unidades, faturamento, ticket médio e alertas."""
    print(LINHA)
    print("RESUMO DE VENDAS")
    print(LINHA)
    print(f"Total de produtos: {len(produtos)}")
    print(f"Total de vendas: {totais['operacoes']}")
    print(f"Unidades vendidas: {totais['unidades']}")
    print(f"Faturamento: {formatar_moeda(totais['faturamento'])}")
    if totais["operacoes"] == 0:
        print("Ticket médio: nenhuma venda realizada até o momento.")
    else:
        print(f"Ticket médio: {formatar_moeda(totais['faturamento'] / totais['operacoes'])}")
    print(f"Produtos em alerta: {contar_alertas(produtos)}")
    print(LINHA)


# ---------------------------------------------------------------------------
# ETAPA 2: ALTERAÇÃO E EXCLUSÃO
# ---------------------------------------------------------------------------
def alterar_produto(produtos):
    """Altera nome, categoria, preço e mínimo (Enter mantém). O código NÃO pode ser alterado."""
    codigo = ler_inteiro("Código do produto a alterar: ", 1)
    produto = buscar_produto(produtos, codigo)
    if produto is None:
        print("Produto não encontrado.")
        return
    print("Enter em branco mantém o valor atual. O código não pode ser alterado.")
    nome = input(f"Nome [{produto['nome']}]: ").strip()
    categoria = input(f"Categoria [{produto['categoria']}]: ").strip()
    preco = ler_decimal(f"Preço [{produto['preco']:.2f}]: ", True)
    minimo = ler_inteiro(f"Mínimo [{produto['minimo']}]: ", 0, True)
    if nome != "":
        produto["nome"] = nome
    if categoria != "":
        produto["categoria"] = categoria.title()
    if preco is not None:
        produto["preco"] = preco
    if minimo is not None:
        produto["minimo"] = minimo
    print("Cadastro do produto atualizado.")


def alterar_cliente(clientes):
    """Altera nome e e-mail do cliente (Enter mantém). O código NÃO pode ser alterado."""
    codigo = ler_inteiro("Código do cliente a alterar: ", 1)
    cliente = buscar_cliente(clientes, codigo)
    if cliente is None:
        print("Cliente não encontrado.")
        return
    print("Enter em branco mantém o valor atual. O código não pode ser alterado.")
    nome = input(f"Nome [{cliente['nome']}]: ").strip()
    email = input(f"E-mail [{cliente['email']}]: ").strip()
    if nome != "":
        cliente["nome"] = nome
    if email != "":
        cliente["email"] = email
    print("Cadastro do cliente atualizado.")


def tem_venda_ativa(vendas, campo, codigo):
    """
    Verifica se existe venda NÃO devolvida (ativa) ligada ao código.
    campo é 'produto' ou 'cliente'. Retorna True/False.
    """
    for v in vendas:
        if v[campo] == codigo and not v["devolvida"]:
            return True
    return False


def excluir_produto(produtos, vendas):
    """Exclui produto (com confirmação), exceto se houver venda ativa. Remove o histórico já devolvido dele."""
    codigo = ler_inteiro("Código do produto a excluir: ", 1)
    produto = buscar_produto(produtos, codigo)
    if produto is None:
        print("Produto não encontrado.")
        return
    if tem_venda_ativa(vendas, "produto", codigo):
        print("Erro: o produto possui vendas ativas (não devolvidas). Exclusão não permitida.")
        return
    if not confirmar(f"Confirma a exclusão de '{produto['nome']}'?"):
        print("Exclusão cancelada.")
        return
    produtos.remove(produto)
    vendas[:] = [v for v in vendas if v["produto"] != codigo]   # só restam devolvidas dele
    print("Produto excluído.")


def excluir_cliente(clientes, vendas):
    """Exclui cliente (com confirmação), exceto se houver venda ativa. Vendas devolvidas viram avulsas."""
    codigo = ler_inteiro("Código do cliente a excluir: ", 1)
    cliente = buscar_cliente(clientes, codigo)
    if cliente is None:
        print("Cliente não encontrado.")
        return
    if tem_venda_ativa(vendas, "cliente", codigo):
        print("Erro: o cliente possui vendas ativas (não devolvidas). Exclusão não permitida.")
        return
    if not confirmar(f"Confirma a exclusão de '{cliente['nome']}'?"):
        print("Exclusão cancelada.")
        return
    clientes.remove(cliente)
    for v in vendas:
        if v["cliente"] == codigo:
            v["cliente"] = None
    print("Cliente excluído.")


# ---------------------------------------------------------------------------
# ETAPA 2: MATRIZ DE MOVIMENTAÇÃO
# ---------------------------------------------------------------------------
def construir_matriz(clientes, produtos, vendas):
    """
    Constrói a matriz (lista aninhada): matriz[i][j] = nº de vendas do cliente i
    (posição em 'clientes') para o produto j (posição em 'produtos').
    """
    matriz = []
    for i in range(len(clientes)):
        linha = []
        for j in range(len(produtos)):
            linha.append(0)
        matriz.append(linha)
    for venda in vendas:
        if venda["cliente"] is not None:
            i = indice_por_codigo(clientes, venda["cliente"])
            j = indice_por_codigo(produtos, venda["produto"])
            if i != -1 and j != -1:
                matriz[i][j] += 1
    return matriz


def calcular_totais_matriz(matriz, qtd_colunas):
    """Retorna (totais_por_linha, totais_por_coluna) da matriz."""
    totais_linha = []
    totais_coluna = [0] * qtd_colunas
    for linha in matriz:
        soma = 0
        for j in range(qtd_colunas):
            soma += linha[j]
            totais_coluna[j] += linha[j]
        totais_linha.append(soma)
    return totais_linha, totais_coluna


def exibir_matriz(clientes, produtos, vendas):
    """Imprime a matriz cliente x produto com totais por linha e por coluna."""
    if len(clientes) == 0 or len(produtos) == 0:
        print("É preciso ter ao menos um cliente e um produto para montar a matriz.")
        return
    matriz = construir_matriz(clientes, produtos, vendas)
    totais_linha, totais_coluna = calcular_totais_matriz(matriz, len(produtos))
    print("MATRIZ DE MOVIMENTAÇÃO (linhas = clientes | colunas = produtos | valor = nº de vendas)")
    cabecalho = f"{'Cliente':<18}"
    for p in produtos:
        cabecalho += f"{p['codigo']:>7}"
    print(cabecalho + f"{'TOTAL':>8}")
    print("-" * len(cabecalho + "   TOTAL"))
    for i in range(len(clientes)):
        texto = f"{clientes[i]['nome'][:16]:<18}"
        for j in range(len(produtos)):
            texto += f"{matriz[i][j]:>7}"
        print(texto + f"{totais_linha[i]:>8}")
    rodape = f"{'TOTAL':<18}"
    for j in range(len(produtos)):
        rodape += f"{totais_coluna[j]:>7}"
    print(rodape + f"{somar_vendas_recursivo(totais_linha):>8}")
    print("Colunas: " + " | ".join(f"{p['codigo']}={p['nome']}" for p in produtos))


# ---------------------------------------------------------------------------
# ETAPA 2: ESTATÍSTICAS, RANKING E RELATÓRIO CONSOLIDADO
# ---------------------------------------------------------------------------
def contar_vendas_por_produto(produtos, vendas):
    """Retorna lista (alinhada a 'produtos') com o nº de vendas realizadas de cada produto."""
    contagens = [0] * len(produtos)
    for v in vendas:
        j = indice_por_codigo(produtos, v["produto"])
        if j != -1:
            contagens[j] += 1
    return contagens


def contar_vendas_por_cliente(clientes, vendas):
    """Retorna lista (alinhada a 'clientes') com o nº de vendas realizadas de cada cliente."""
    contagens = [0] * len(clientes)
    for v in vendas:
        if v["cliente"] is not None:
            i = indice_por_codigo(clientes, v["cliente"])
            if i != -1:
                contagens[i] += 1
    return contagens


def escolher_extremo(nomes, valores, maior=True):
    """
    Retorna o índice do maior (ou menor) valor. Empate: vence o nome em ordem alfabética.
    Retorna -1 se a lista estiver vazia.
    """
    melhor = -1
    for i in range(len(valores)):
        if melhor == -1:
            melhor = i
        elif maior and valores[i] > valores[melhor]:
            melhor = i
        elif not maior and valores[i] < valores[melhor]:
            melhor = i
        elif valores[i] == valores[melhor] and nomes[i].lower() < nomes[melhor].lower():
            melhor = i
    return melhor


def calcular_indicadores(produtos, clientes, vendas):
    """Calcula as estatísticas de uso e retorna um dicionário com os resultados."""
    por_produto = contar_vendas_por_produto(produtos, vendas)
    por_cliente = contar_vendas_por_cliente(clientes, vendas)
    nomes_produtos = [p["nome"] for p in produtos]
    nomes_clientes = [c["nome"] for c in clientes]
    total = somar_vendas_recursivo(por_produto)            # uso da recursão (Requisito 14)
    total_clientes = somar_vendas_recursivo(por_cliente)

    resultado = {"total": total, "mais_vendido": None, "menos_vendido": None, "melhor_cliente": None}
    resultado["media_cliente"] = total_clientes / len(clientes) if len(clientes) > 0 else 0
    resultado["media_produto"] = total / len(produtos) if len(produtos) > 0 else 0

    if total > 0:
        i = escolher_extremo(nomes_produtos, por_produto, True)
        resultado["mais_vendido"] = (nomes_produtos[i], por_produto[i])
        # menos vendido: só entre os que tiveram ao menos uma venda
        nomes_pos = []
        valores_pos = []
        for k in range(len(por_produto)):
            if por_produto[k] > 0:
                nomes_pos.append(nomes_produtos[k])
                valores_pos.append(por_produto[k])
        i = escolher_extremo(nomes_pos, valores_pos, False)
        resultado["menos_vendido"] = (nomes_pos[i], valores_pos[i])
    if total_clientes > 0:
        i = escolher_extremo(nomes_clientes, por_cliente, True)
        resultado["melhor_cliente"] = (nomes_clientes[i], por_cliente[i])

    disponiveis = 0
    for p in produtos:
        if p["qtd"] > 0:
            disponiveis += 1
    if len(produtos) > 0:
        resultado["pct_disponiveis"] = disponiveis / len(produtos) * 100
        resultado["pct_sem_estoque"] = 100 - resultado["pct_disponiveis"]
    else:
        resultado["pct_disponiveis"] = 0
        resultado["pct_sem_estoque"] = 0
    resultado["por_produto"] = por_produto
    return resultado


def exibir_analise(produtos, clientes, vendas):
    """Imprime a análise estatística de uso do sistema."""
    ind = calcular_indicadores(produtos, clientes, vendas)
    print(LINHA)
    print("ANÁLISE ESTATÍSTICA")
    print(LINHA)
    print(f"Total de vendas realizadas: {ind['total']}")
    if ind["total"] == 0:
        print("Nenhuma venda registrada: médias e destaques indisponíveis.")
    else:
        print(f"Média de vendas por cliente: {ind['media_cliente']:.2f}")
        print(f"Média de vendas por produto: {ind['media_produto']:.2f}")
        print(f"Produto mais vendido: {ind['mais_vendido'][0]} ({ind['mais_vendido'][1]} vendas)")
        print(f"Produto menos vendido (com ao menos 1 venda): "
              f"{ind['menos_vendido'][0]} ({ind['menos_vendido'][1]} vendas)")
        if ind["melhor_cliente"] is None:
            print("Cliente que mais comprou: nenhuma venda associada a clientes.")
        else:
            print(f"Cliente que mais comprou: {ind['melhor_cliente'][0]} ({ind['melhor_cliente'][1]} vendas)")
    print(f"Produtos com estoque disponível: {ind['pct_disponiveis']:.1f}%")
    print(f"Produtos sem estoque: {ind['pct_sem_estoque']:.1f}%")
    print(LINHA)


def deve_trocar(a, b):
    """
    Critério de ordenação do ranking: mais vendas primeiro; em caso de empate,
    ordem alfabética do nome. Retorna True se 'a' deve vir depois de 'b'.
    """
    return a["vendas"] < b["vendas"] or (a["vendas"] == b["vendas"] and a["nome"].lower() > b["nome"].lower())


def ordenar_ranking(itens):
    """
    Ordena (Bubble Sort) uma CÓPIA da lista de itens do ranking.
    A lista original não é alterada. Retorna a lista ordenada.
    """
    lista = itens[:]
    n = len(lista)
    for i in range(n - 1):
        for j in range(n - 1 - i):
            if deve_trocar(lista[j], lista[j + 1]):
                auxiliar = lista[j]
                lista[j] = lista[j + 1]
                lista[j + 1] = auxiliar
    return lista


def montar_ranking(produtos, vendas):
    """Cria (dinamicamente) os itens do ranking a partir dos produtos e retorna-os ordenados."""
    contagens = contar_vendas_por_produto(produtos, vendas)
    itens = []
    for i in range(len(produtos)):
        itens.append({
            "codigo": produtos[i]["codigo"],
            "nome": produtos[i]["nome"],
            "categoria": produtos[i]["categoria"],
            "vendas": contagens[i],
        })
    return ordenar_ranking(itens)


def exibir_ranking(produtos, vendas):
    """Imprime o ranking de produtos por número de vendas realizadas."""
    if len(produtos) == 0:
        print("Nenhum produto cadastrado.")
        return
    ranking = montar_ranking(produtos, vendas)
    print(f"{'Pos':<5}{'Cód':<7}{'Produto':<24}{'Categoria':<14}{'Vendas':>7}")
    print("-" * 57)
    for posicao in range(len(ranking)):
        item = ranking[posicao]
        print(f"{posicao + 1:<5}{item['codigo']:<7}{item['nome'][:22]:<24}"
              f"{item['categoria'][:12]:<14}{item['vendas']:>7}")


def contar_por_categoria(produtos):
    """Retorna um dicionário {categoria: quantidade de produtos}."""
    contagem = {}
    for p in produtos:
        contagem[p["categoria"]] = contagem.get(p["categoria"], 0) + 1
    return contagem


def relatorio_consolidado(produtos, clientes, vendas, totais):
    """Relatório final consolidado com os principais números do sistema."""
    ind = calcular_indicadores(produtos, clientes, vendas)
    devolvidas = 0
    for v in vendas:
        if v["devolvida"]:
            devolvidas += 1
    ativas = len(vendas) - devolvidas
    print(LINHA)
    print("RELATÓRIO CONSOLIDADO")
    print(LINHA)
    print(f"Total de produtos cadastrados: {len(produtos)}")
    print(f"Total de clientes cadastrados: {len(clientes)}")
    print(f"Total de vendas realizadas: {len(vendas)}")
    print(f"Total de vendas ativas: {ativas}")
    print(f"Total de devoluções realizadas: {devolvidas}")
    print(f"Faturamento líquido: {formatar_moeda(totais['faturamento'])}")
    if ind["mais_vendido"] is None:
        print("Produto mais vendido: sem vendas registradas.")
    else:
        print(f"Produto mais vendido: {ind['mais_vendido'][0]} ({ind['mais_vendido'][1]} vendas)")
    if ind["melhor_cliente"] is None:
        print("Cliente que mais comprou: sem vendas associadas a clientes.")
    else:
        print(f"Cliente que mais comprou: {ind['melhor_cliente'][0]} ({ind['melhor_cliente'][1]} vendas)")
    por_categoria = contar_por_categoria(produtos)
    if len(por_categoria) == 0:
        print("Categorias: nenhum produto cadastrado.")
    else:
        nomes = list(por_categoria.keys())
        valores = list(por_categoria.values())
        i = escolher_extremo(nomes, valores, True)
        print(f"Categoria com mais produtos: {nomes[i]} ({valores[i]})")
        print("Produtos por categoria:")
        for k in range(len(nomes)):
            print(f"   - {nomes[k]}: {valores[k]}")
    usados = 0
    for qtd_vendas in ind["por_produto"]:
        if qtd_vendas > 0:
            usados += 1
    pct = usados / len(produtos) * 100 if len(produtos) > 0 else 0
    print(f"Utilização do catálogo: {pct:.1f}% ({usados} de {len(produtos)} produtos já vendidos)")
    print(LINHA)


# ---------------------------------------------------------------------------
# ETAPA 2: OPÇÕES DE MENU PARA RECURSÃO
# ---------------------------------------------------------------------------
def consultar_busca_recursiva(produtos):
    """Pede um código e consulta o produto usando buscar_produto_recursivo()."""
    codigo = ler_inteiro("Código do produto (busca recursiva): ", 1)
    produto = buscar_produto_recursivo(produtos, codigo, 0)
    if produto is None:
        print("Resultado da busca recursiva: None (produto não encontrado).")
    else:
        print(f"Encontrado: {produto['codigo']} - {produto['nome']} ({produto['categoria']}) "
              f"- {formatar_moeda(produto['preco'])} - estoque {produto['qtd']}")


def consultar_soma_recursiva(produtos, vendas):
    """Mostra a soma recursiva das vendas por produto, com o rastreio das chamadas."""
    contagens = contar_vendas_por_produto(produtos, vendas)
    print(f"Vendas por produto (lista): {contagens}")
    soma = somar_vendas_recursivo(contagens, rastrear=len(contagens) <= 8)
    print(f"Soma recursiva de vendas: {soma}")


# ---------------------------------------------------------------------------
# DADOS DE DEMONSTRAÇÃO (apoio para testes e para o vídeo)
# ---------------------------------------------------------------------------
def carregar_dados_demo(produtos, clientes, vendas, totais):
    """Carrega um conjunto pequeno de dados, apenas se o sistema estiver vazio."""
    if len(produtos) > 0 or len(clientes) > 0:
        print("Carregue os dados de demonstração apenas com o sistema vazio.")
        return
    produtos.append(criar_produto(1001, "Mouse Gamer", "Periféricos", 89.90, 20, 5))
    produtos.append(criar_produto(1002, "Teclado Mecânico", "Periféricos", 249.90, 8, 3))
    produtos.append(criar_produto(1003, "Monitor 24 pol", "Monitores", 799.00, 4, 2))
    produtos.append(criar_produto(1004, "Cabo HDMI", "Acessórios", 29.90, 2, 5))
    produtos.append(criar_produto(1005, "Webcam Full HD", "Periféricos", 159.90, 6, 2))
    produtos.append(criar_produto(1006, "Pendrive 64GB", "Acessórios", 39.90, 0, 4))
    clientes.append({"codigo": 1, "nome": "Ana Souza", "email": "ana@email.com"})
    clientes.append({"codigo": 2, "nome": "Bruno Lima", "email": "bruno@email.com"})
    clientes.append({"codigo": 3, "nome": "Carla Dias", "email": ""})
    processar_venda(produtos[0], 1, 3, vendas, totais)   # Ana   - Mouse x3
    processar_venda(produtos[0], 2, 2, vendas, totais)   # Bruno - Mouse x2
    processar_venda(produtos[0], 1, 1, vendas, totais)   # Ana   - Mouse x1
    processar_venda(produtos[1], 1, 1, vendas, totais)   # Ana   - Teclado x1
    processar_venda(produtos[2], 2, 1, vendas, totais)   # Bruno - Monitor x1
    processar_venda(produtos[3], 3, 1, vendas, totais)   # Carla - Cabo HDMI x1
    processar_venda(produtos[4], 3, 1, vendas, totais)   # Carla - Webcam x1
    print("Dados de demonstração carregados (6 produtos, 3 clientes, 7 vendas).")


# ---------------------------------------------------------------------------
# PROGRAMA PRINCIPAL
# ---------------------------------------------------------------------------
def main():
    """Laço principal: exibe o menu, lê a opção e despacha com match ... case."""
    produtos = []
    clientes = []
    vendas = []
    totais = {"faturamento": 0.0, "unidades": 0, "operacoes": 0, "proximo_id": 1}

    executando = True
    while executando:
        exibir_menu()
        opcao = input("Informe a opção desejada: ").strip()
        print()
        match opcao:
            case "1":
                cadastrar_produto(produtos)
            case "2":
                cadastrar_cliente(clientes)
            case "3":
                listar_produtos(produtos)
            case "4":
                listar_clientes(clientes)
            case "5":
                consultar_produto(produtos)
            case "6":
                registrar_entrada(produtos)
            case "7":
                registrar_venda(produtos, clientes, vendas, totais)
            case "8":
                registrar_devolucao(produtos, vendas, totais)
            case "9":
                listar_estoque_baixo(produtos)
            case "10":
                resumo_vendas(produtos, totais)
            case "11":
                alterar_produto(produtos)
            case "12":
                alterar_cliente(clientes)
            case "13":
                excluir_produto(produtos, vendas)
            case "14":
                excluir_cliente(clientes, vendas)
            case "15":
                exibir_matriz(clientes, produtos, vendas)
            case "16":
                exibir_analise(produtos, clientes, vendas)
            case "17":
                exibir_ranking(produtos, vendas)
            case "18":
                consultar_busca_recursiva(produtos)
            case "19":
                consultar_soma_recursiva(produtos, vendas)
            case "20":
                relatorio_consolidado(produtos, clientes, vendas, totais)
            case "21":
                carregar_dados_demo(produtos, clientes, vendas, totais)
            case "0":
                print("Encerrando o StockPy. Até logo!")
                executando = False
            case _:
                print("Opção inválida! Escolha um número do menu.")
        print()


if __name__ == "__main__":
    main()