import csv
import os
from collections import Counter, defaultdict
from datetime import datetime


# ============================================================
# 1. FUNÇÃO: Ler e analisar o arquivo CSV
# ============================================================
def analisar_arquivo(caminho_arquivo, top_n=12):
    """
    Lê o arquivo CSV, conta quantas vezes cada 'rule.description' aparece
    e retorna estatísticas estruturadas.

    Retorna:
        - resultados (lista de dicionários)
        - total_registros
        - total_descricoes_unicas
        - objeto Counter com todas as frequências
    """

    contagem_descricoes = Counter()
    dados_lidos = []

    try:
        # Abre o arquivo ignorando erros de encoding
        with open(caminho_arquivo, 'r', encoding='utf-8', errors='ignore') as arquivo:
            leitor = csv.DictReader(arquivo)

            for linha in leitor:
                descricao = linha.get("rule.description")

                if descricao:
                    contagem_descricoes[descricao] += 1
                    nivel = linha.get("rule.level", "N/A")
                    dados_lidos.append((descricao, nivel))

        total_registros = len(dados_lidos)

        # Agrupar todos os níveis associados a cada descrição
        niveis_por_descricao = defaultdict(set)
        for descricao, nivel in dados_lidos:
            niveis_por_descricao[descricao].add(nivel)

        # Preparar lista final (somente top_n mais comuns)
        resultados = []
        for posicao, (descricao, freq) in enumerate(contagem_descricoes.most_common(top_n), start=1):

            percentual = (freq / total_registros) * 100
            niveis_encontrados = niveis_por_descricao[descricao]

            if len(niveis_encontrados) == 1:
                nivel_final = next(iter(niveis_encontrados))
            else:
                nivel_final = f"Múltiplos ({len(niveis_encontrados)})"

            resultados.append({
                "posicao": posicao,
                "descricao": descricao,
                "frequencia": freq,
                "percentual": percentual,
                "nivel": nivel_final
            })

        return resultados, total_registros, len(contagem_descricoes), contagem_descricoes

    except FileNotFoundError:
        print(f"\n❌ Arquivo não encontrado: {caminho_arquivo}")
    except Exception as erro:
        print(f"\n❌ Erro ao processar o arquivo: {erro}")

    return None



# ============================================================
# 2. FUNÇÃO: Exibir resultados no console
# ============================================================
def exibir_resultados(resultados, total, unicos, top_n, counter_obj):
    """
    Recebe os resultados já processados e exibe em formato tabular
    com estatísticas.
    """

    print("\n" + "="*120)
    print(f"📊 TOP {top_n} DESCRIÇÕES MAIS FREQUENTES")
    print(f"{'#':<3} {'Freq':<8} {'%':<6} {'Nível':<12} Descrição")
    print("-"*120)

    for r in resultados:
        print(f"{r['posicao']:<3} {r['frequencia']:<8} {r['percentual']:5.1f}%  {r['nivel']:<12} {r['descricao']}")

    print("\n" + "="*120)
    print("📈 RESUMO GERAL:")
    print(f"  • Total de registros: {total}")
    print(f"  • Descrições únicas: {unicos}")

    soma_top = sum(r["frequencia"] for r in resultados)
    print(f"  • Cobertura do Top {top_n}: {soma_top / total * 100:.1f}%")

    if top_n < unicos:
        print(f"  • Restantes: {unicos - top_n} descrições ({total - soma_top} registros)")

    print("="*120)



# ============================================================
# 3. FUNÇÃO: Perguntar ao usuário quantos resultados mostrar
# ============================================================
def perguntar_quantidade_resultados(total_registros, descricoes_unicas):
    """
    Pergunta ao usuário quantos resultados deseja exibir.
    Faz validações para evitar números inválidos.
    """

    print("\n📊 Estatísticas iniciais:")
    print(f"  • Total de registros: {total_registros:,}")
    print(f"  • Descrições únicas: {descricoes_unicas:,}")
    print("="*50)

    while True:
        entrada = input(
            f"\n🔢 Quantos resultados deseja ver? (Padrão 12, Máximo {descricoes_unicas}): "
        ).strip()

        if entrada == "":
            return 12

        try:
            n = int(entrada)

            if n <= 0:
                print("❌ Digite um número positivo.")
                continue

            if n > descricoes_unicas:
                print(f"⚠️ Existem apenas {descricoes_unicas} descrições únicas. Usando o máximo.")
                return descricoes_unicas

            if n > 50:
                confirmar = input("⚠️ Isso pode gerar uma tabela muito grande. Continuar? (s/n): ").strip().lower()
                if confirmar != "s":
                    continue

            return n

        except ValueError:
            print("❌ Digite um número válido.")



# ============================================================
# 4. FUNÇÃO: Salvar resultados em CSV
# ============================================================
def salvar_resultados(resultados, total, unicos, top_n, caminho, counter_obj):
    """
    Salva todos os resultados no CSV incluindo:
    • Top N
    • Resumo estatístico
    • Todas as descrições (opcional)
    """

    try:
        with open(caminho, "w", newline="", encoding="utf-8") as arq:
            writer = csv.writer(arq)

            # Cabeçalho
            writer.writerow(["ANÁLISE DE rule.description"])
            writer.writerow(["Data:", datetime.now().strftime("%Y-%m-%d %H:%M:%S")])
            writer.writerow([])
            writer.writerow(["Posição", "Frequência", "Percentual (%)", "Nível", "Descrição"])

            # Top N
            for r in resultados:
                writer.writerow([
                    r["posicao"], r["frequencia"], f"{r['percentual']:.2f}", r["nivel"], r["descricao"]
                ])

            # Resumo
            writer.writerow([])
            writer.writerow(["RESUMO"])
            writer.writerow(["Total registros", total])
            writer.writerow(["Descrições únicas", unicos])

            soma_top = sum(r["frequencia"] for r in resultados)
            writer.writerow(["Cobertura do Top N", f"{soma_top / total * 100:.2f}%"])

            # Lista completa (ordenada)
            if top_n < unicos:
                writer.writerow([])
                writer.writerow(["TODAS AS DESCRIÇÕES (ORDENADAS)"])
                writer.writerow(["Descrição", "Frequência", "Percentual (%)"])

                for descricao, freq in sorted(counter_obj.items()):
                    writer.writerow([descricao, freq, f"{freq / total * 100:.2f}"])

        print(f"\n✅ Arquivo salvo em: {caminho}")
        return True

    except Exception as erro:
        print(f"\n❌ Erro ao salvar arquivo: {erro}")
        return False



# ============================================================
# 5. FUNÇÃO: Selecionar arquivo CSV
# ============================================================
def selecionar_arquivo():
    """
    Lista arquivos CSV no diretório atual e permite ao usuário escolher um.
    """

    print("\n📁 SELEÇÃO DE ARQUIVO")
    print("="*50)

    arquivos = [f for f in os.listdir(".") if f.lower().endswith(".csv")]

    if arquivos:
        print("\nArquivos disponíveis:")
        for i, arq in enumerate(arquivos, 1):
            print(f"  [{i}] {arq}")
        print("  [0] Digitar caminho manualmente")

        try:
            escolha = int(input("\nEscolha o arquivo: "))
            if escolha == 0:
                return input("Digite o caminho completo: ").strip()
            if 1 <= escolha <= len(arquivos):
                return arquivos[escolha - 1]

        except:
            pass

        print("❌ Entrada inválida.")
        return input("Digite o caminho completo: ").strip()

    else:
        print("ℹ️ Nenhum CSV encontrado.")
        return input("Digite o caminho completo: ").strip()



# ============================================================
# 6. FUNÇÃO: Escolher onde salvar
# ============================================================
def selecionar_local_salvar():
    """
    Permite escolher um nome de arquivo ou usar o nome sugerido.
    """

    print("\n💾 SALVAR RESULTADOS")
    print("="*50)

    nome_sugerido = f"analise_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
    print(f"Sugerido: {nome_sugerido}")

    print("\nOpções:")
    print("  1. Usar nome sugerido")
    print("  2. Informar nome manualmente")
    print("  3. Cancelar")

    escolha = input("\nEscolha: ").strip()

    if escolha == "1":
        return nome_sugerido
    if escolha == "2":
        nome = input("Digite o nome: ").strip()
        if not nome.lower().endswith(".csv"):
            nome += ".csv"
        return nome
    return None



# ============================================================
# 7. FUNÇÃO PRINCIPAL
# ============================================================
def main():
    print("\n🔍 ANALISADOR DE 'rule.description'")
    print("="*50)

    caminho = selecionar_arquivo()
    if not caminho:
        print("❌ Nenhum arquivo selecionado.")
        return

    print("\n⏳ Analisando arquivo...")

    preliminar = analisar_arquivo(caminho, top_n=1)
    if preliminar is None:
        return

    _, total, unicos, counter = preliminar

    # Quantos resultados exibir?
    top_n = perguntar_quantidade_resultados(total, unicos)

    # Análise final
    resultados, total, unicos, counter = analisar_arquivo(caminho, top_n)

    # Exibir
    exibir_resultados(resultados, total, unicos, top_n, counter)

    # Salvamento
    while True:
        opc = input("\n💾 Deseja salvar o resultado? (s/n): ").strip().lower()
        if opc == "s":
            caminho_salvar = selecionar_local_salvar()
            if caminho_salvar:
                salvar_resultados(resultados, total, unicos, top_n, caminho_salvar, counter)
            break
        elif opc == "n":
            break

    # Reiniciar
    reiniciar = input("\n🔄 Nova análise? (s/n): ").strip().lower()
    if reiniciar == "s":
        main()
    else:
        print("\n👋 Encerrado. Obrigado por usar o analisador!")



# ============================================================
# EXECUÇÃO
# ============================================================
if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n⚠️ Interrompido pelo usuário.")
