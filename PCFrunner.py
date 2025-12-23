import requests
import json
import os
import argparse
import sys
from datetime import datetime

def run_pcf_and_save_result(hpo_string: str, file_id: str = None):
    """
    セミコロン区切りのHPO文字列を受け取り、PubCaseFinder APIを実行して、
    結果をJSONファイルに書き出す関数。

    Args:
        hpo_string (str): 'HP:000123;HP:000456' のような形式のHPO ID文字列。
        file_id (str, optional): 出力ファイル名のプレフィックス。指定しない場合はタイムスタンプが使われる。
    """
    # HPO文字列をAPIで使えるようにカンマ区切りに変換
    hpo_ids = hpo_string.replace(';', ',').replace(' ', '')
    
    api_url = f"https://pubcasefinder.dbcls.jp/api/pcf_get_ranked_list?target=omim&format=json&hpo_id={hpo_ids}"

    print(f"PubCaseFinder APIにリクエストを送信します...")
    print(f"HPO IDs: {hpo_ids}")

    try:
        # APIにリクエストを送信 (タイムアウトを60秒に設定)
        response = requests.get(api_url, timeout=60)
        # ステータスコードが200番台でない場合は例外を発生
        response.raise_for_status()
        
        # レスポンスをJSONとして取得
        result_data = response.json()
        print("APIから結果を受信しました。")

    except requests.exceptions.RequestException as e:
        print(f"APIリクエスト中にエラーが発生しました: {e}", file=sys.stderr)
        return
    except json.JSONDecodeError:
        print(f"APIからのレスポンスがJSON形式ではありませんでした。レスポンス内容:\n{response.text}", file=sys.stderr)
        return

    # --- 結果の上位5件をターミナルに表示 ---
    print("\n========== 予測結果 (上位5件) ==========")
    if result_data and isinstance(result_data, list):
        # ヘッダーを表示
        print(f"{'No.':<4}{'Disease Name':<50}{'OMIM ID':<10}{'Score':<10}")
        print("-" * 84)
        for i, item in enumerate(result_data[:5]):
            name = item.get("omim_disease_name_en", "N/A")
            omim_id = item.get("id", "N/A")
            score = item.get("score", "N/A")
            
            # 疾患名が長い場合は丸める
            if len(name) > 48:
                name = name[:47] + "..."

            print(f"{i+1:<4}{name:<50}{str(omim_id):<10}{score:<10.4f}")
    else:
        print("予測結果が見つからないか、予期しない形式です。")
    print("=========================================\n")

    # --- 結果をファイルに保存 ---
    # 出力ディレクトリを指定
    output_dir = "PCF_res"
    os.makedirs(output_dir, exist_ok=True)

    # ファイル名を決定
    if file_id:
        json_filename = f"{file_id}.json"
    else:
        # IDが指定されない場合は、現在時刻からユニークなファイル名を生成
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        json_filename = f"pcf_result_{timestamp}.json"
    
    output_filepath = os.path.join(output_dir, json_filename)

    # 結果全体をJSONファイルに書き込み
    try:
        with open(output_filepath, "w", encoding="utf-8") as f:
            json.dump(result_data, f, indent=4, ensure_ascii=False)
        print(f"結果全体を '{output_filepath}' に保存しました。")
    except Exception as e:
        print(f"ファイルへの書き込み中にエラーが発生しました: {e}", file=sys.stderr)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(
        description="HPO用語リストをPubCaseFinder APIに送信し、疾患を予測して結果をJSONファイルに保存します。"
    )
    parser.add_argument(
        "hpo_string", 
        help="解析したいHPO用語のリスト。セミコロン区切りで引用符で囲んでください。例: 'HP:000123;HP:000456'"
    )
    parser.add_argument(
        "--id", 
        help="出力するJSONファイルのID（ファイル名になります）。指定しない場合はタイムスタンプが使われます。"
    )
    
    args = parser.parse_args()

    try:
        run_pcf_and_save_result(args.hpo_string, args.id)
    except Exception as e:
        print(f"予期せぬエラーが発生しました: {e}", file=sys.stderr)