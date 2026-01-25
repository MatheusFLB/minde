import csv
import os
from collections import Counter, defaultdict
from datetime import datetime


# ============================================================
# LANGUAGE SUPPORT
# ============================================================

LANG = "en"

TRANSLATIONS = {
    "en": {
        "app_title": "🔍 'rule.description' ANALYZER",
        "file_selection": "📁 FILE SELECTION",
        "choose_file": "Choose a file: ",
        "enter_path": "Enter full path: ",
        "no_file": "❌ No file selected.",
        "selected_file": "📄 Selected file",
        "analyzing": "⏳ Analyzing file...",
        "top_title": "📊 TOP {n} MOST FREQUENT DESCRIPTIONS",
        "general_summary": "📈 GENERAL SUMMARY:",
        "total_records": "Total records",
        "unique_descriptions": "Unique descriptions",
        "top_coverage": "Top {n} coverage",
        "remaining": "Remaining",
        "ask_top": "🔢 How many results do you want to see? (Default 12, Max {max}): ",
        "invalid_number": "❌ Enter a valid number.",
        "positive_number": "❌ Enter a positive number.",
        "large_table": "⚠️ This may generate a very large table. Continue? (y/n): ",
        "save_question": "💾 Do you want to save the result? (y/n): ",
        "file_saved": "✅ File saved to",
        "save_results": "💾 SAVE RESULTS",
        "suggested": "Suggested",
        "new_analysis": "🔄 New analysis? (y/n): ",
        "goodbye": "👋 Finished. Thanks for using the analyzer!",
        "lang_select": "🌍 Select language / Selecione o idioma:",
        "lang_option": "  [{i}] {name}",
        "invalid_choice": "❌ Invalid choice."
    },
    "pt": {
        "app_title": "🔍 ANALISADOR DE 'rule.description'",
        "file_selection": "📁 SELEÇÃO DE ARQUIVO",
        "choose_file": "Escolha o arquivo: ",
        "enter_path": "Digite o caminho completo: ",
        "no_file": "❌ Nenhum arquivo selecionado.",
        "selected_file": "📄 Arquivo selecionado",
        "analyzing": "⏳ Analisando arquivo...",
        "top_title": "📊 TOP {n} DESCRIÇÕES MAIS FREQUENTES",
        "general_summary": "📈 RESUMO GERAL:",
        "total_records": "Total de registros",
        "unique_descriptions": "Descrições únicas",
        "top_coverage": "Cobertura do Top {n}",
        "remaining": "Restantes",
        "ask_top": "🔢 Quantos resultados deseja ver? (Padrão 12, Máximo {max}): ",
        "invalid_number": "❌ Digite um número válido.",
        "positive_number": "❌ Digite um número positivo.",
        "large_table": "⚠️ Isso pode gerar uma tabela muito grande. Continuar? (s/n): ",
        "save_question": "💾 Deseja salvar o resultado? (s/n): ",
        "file_saved": "✅ Arquivo salvo em",
        "save_results": "💾 SALVAR RESULTADOS",
        "suggested": "Sugerido",
        "new_analysis": "🔄 Nova análise? (s/n): ",
        "goodbye": "👋 Encerrado. Obrigado por usar o analisador!",
        "lang_select": "🌍 Select language / Selecione o idioma:",
        "lang_option": "  [{i}] {name}",
        "invalid_choice": "❌ Escolha inválida."
    }
}


def t(key, **kwargs):
    text = TRANSLATIONS.get(LANG, {}).get(key, key)
    return text.format(**kwargs)


def select_language():
    global LANG
    print("\n🌍 Select language / Selecione o idioma:")
    print("  [1] English")
    print("  [2] Português")

    choice = input("\nChoose / Escolha: ").strip()
    LANG = "pt" if choice == "2" else "en"


# ============================================================
# CORE ANALYSIS FUNCTIONS (ENGLISH)
# ============================================================

def analyze_file(file_path, top_n=12):
    description_counter = Counter()
    read_data = []

    with open(file_path, 'r', encoding='utf-8', errors='ignore') as file:
        reader = csv.DictReader(file)

        for row in reader:
            description = row.get("rule.description")
            if description:
                description = description.strip()
                description_counter[description] += 1
                level = row.get("rule.level", "N/A")
                read_data.append((description, level))

    total_records = len(read_data)

    levels_by_description = defaultdict(set)
    for description, level in read_data:
        levels_by_description[description].add(level)

    results = []
    for position, (description, freq) in enumerate(
        description_counter.most_common(top_n), start=1
    ):
        percentage = (freq / total_records * 100) if total_records else 0
        levels = levels_by_description[description]

        final_level = (
            next(iter(levels))
            if len(levels) == 1
            else f"Multiple ({len(levels)})"
        )

        results.append({
            "position": position,
            "description": description,
            "frequency": freq,
            "percentage": percentage,
            "level": final_level
        })

    return results, total_records, len(description_counter), description_counter


def display_results(results, total, unique, top_n):
    print("\n" + "=" * 120)
    print(t("top_title", n=top_n))
    print(f"{'#':<3} {'Freq':<8} {'%':<6} {'Level':<12} Description")
    print("-" * 120)

    for r in results:
        print(
            f"{r['position']:<3} {r['frequency']:<8} "
            f"{r['percentage']:5.1f}%  {r['level']:<12} {r['description']}"
        )

    print("\n" + "=" * 120)
    print(t("general_summary"))
    print(f"  • {t('total_records')}: {total}")
    print(f"  • {t('unique_descriptions')}: {unique}")

    top_sum = sum(r["frequency"] for r in results)
    coverage = (top_sum / total * 100) if total else 0
    print(f"  • {t('top_coverage', n=top_n)}: {coverage:.1f}%")

    if top_n < unique:
        print(f"  • {t('remaining')}: {unique - top_n} ({total - top_sum})")

    print("=" * 120)


# ============================================================
# MAIN
# ============================================================

def main():
    select_language()

    print("\n" + t("app_title"))
    print("=" * 50)

    files = [f for f in os.listdir(".") if f.lower().endswith(".csv")]

    print("\n" + t("file_selection"))
    print("=" * 50)

    if files:
        for i, f in enumerate(files, 1):
            print(f"  [{i}] {f}")
        print("  [0] " + t("enter_path"))

        choice = input("\n" + t("choose_file"))
        if choice == "0":
            file_path = input(t("enter_path")).strip()
        elif choice.isdigit() and 1 <= int(choice) <= len(files):
            file_path = files[int(choice) - 1]
        else:
            print(t("invalid_choice"))
            return
    else:
        file_path = input(t("enter_path")).strip()

    if not file_path:
        print(t("no_file"))
        return

    print(f"\n{t('selected_file')}: {file_path}")
    print("\n" + t("analyzing"))

    results, total, unique, counter = analyze_file(file_path)

    top_n = input(t("ask_top", max=unique)).strip()
    top_n = int(top_n) if top_n.isdigit() else 12

    results, total, unique, counter = analyze_file(file_path, top_n)

    display_results(results, total, unique, top_n)

    save = input("\n" + t("save_question")).strip().lower()
    if save in ("y", "s"):
        name = f"analysis_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
        save_results(results, total, unique, top_n, name, counter)
        print(f"{t('file_saved')}: {name}")

    restart = input("\n" + t("new_analysis")).strip().lower()
    if restart in ("y", "s"):
        main()
    else:
        print("\n" + t("goodbye"))


if __name__ == "__main__":
    main()
