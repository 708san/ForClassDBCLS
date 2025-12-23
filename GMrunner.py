import base64
import requests
import json
import os
import argparse
from dotenv import load_dotenv


def run_gestalt_matcher_and_save_result(image_path: str):
    """
    顔画像のパスを受け取り、GestaltMatcher APIを実行して、
    結果をJSONファイルに書き出す関数。
    出力ファイルは元画像と同じ階層に「(元画像名).json」として保存されます。
    また、上位5疾患の情報がターミナルに表示され(るはず)です
    認証情報は.envに記載した GESTALT_API_USER, GESTALT_API_PASS から取得します。

    GESTALT_API_USER=***
    GESTALT_API_PASS=***

    Args:
        image_path (str): 画像ファイルのパス。
    """
    # .envファイルから環境変数を読み込む
    load_dotenv()
    api_url = "https://dev-pubcasefinder.dbcls.jp/gm_endpoint/predict"
    username = os.environ.get("GESTALT_API_USER")
    password = os.environ.get("GESTALT_API_PASS")

    # 認証情報が環境変数に設定されているか確認
    if not username or not password:
        raise ValueError("環境変数 GESTALT_API_USER または GESTALT_API_PASS が設定されていません。")

    # 画像ファイルが存在するか確認
    if not os.path.exists(image_path):
        raise FileNotFoundError(f"画像ファイルが見つかりません: {image_path}")

    # 画像をbase64にエンコード
    with open(image_path, "rb") as f:
        img_b64 = base64.b64encode(f.read()).decode("utf-8")

    headers = {"Content-Type": "application/json"}
    payload = {"img": img_b64}

    print(f"'{image_path}' の解析をAPIにリクエストします...")

    # APIにリクエストを送信
    response = requests.post(
        api_url,
        headers=headers,
        data=json.dumps(payload),
        auth=(username, password)
    )

    # エラーがあれば例外を発生させる
    response.raise_for_status()
    
    # レスポンスをJSONとして取得
    result_data = response.json()
    
    print("APIから結果を受信しました。ファイルに保存します。")

    # suggested_syndromes_list の上位5件をターミナルに表示
    print("\n========== 予測結果 (上位5件) ==========")
    syndromes = result_data.get("suggested_syndromes_list", [])
    if syndromes:
        # ヘッダーを表示
        print(f"{'No.':<4}{'Syndrome Name':<50}{'OMIM ID':<10}{'Distance':<10}")
        print("-" * 80)
        for i, syndrome in enumerate(syndromes[:5]):
            name = syndrome.get("syndrome_name", "N/A")
            omim = syndrome.get("omim_id", "N/A")
            distance = syndrome.get("distance", "N/A")
            
            # 50文字以上に丸める
            if len(name) > 48:
                name = name[:47] + "..."

            print(f"{i+1:<4}{name:<50}{str(omim):<10}{str(distance):<10}")
    else:
        print("予測結果 (suggested_syndromes_list) がレスポンスに含まれていません。")
    print("=========================================\n")



    # 出力ディレクトリを指定
    output_dir = "GM_res"
    # ディレクトリが存在しない場合は作成
    os.makedirs(output_dir, exist_ok=True)

    # 元の画像ファイル名からベース名を取得 (例: path/to/image.jpg -> image.jpg)
    base_filename = os.path.basename(image_path)
    # 拡張子を.jsonに変更 (例: image.jpg -> image.json)
    json_filename = os.path.splitext(base_filename)[0] + ".json"
    
    # 出力先のフルパスを生成 (例: GM_res/image.json)
    output_filepath = os.path.join(output_dir, json_filename)
    # 結果をJSONファイルに書き込み
    with open(output_filepath, "w", encoding="utf-8") as f:
        json.dump(result_data, f, indent=4, ensure_ascii=False)

    print(f"結果を '{output_filepath}' に保存しました。")


if __name__ == '__main__':
    # コマンドライン引数を解析するための準備
    parser = argparse.ArgumentParser(
        description="GestaltMatcher APIを実行して、顔画像から疾患を予測し結果をJSONファイルに保存します。"
    )
    # 'image_path'という名前で、必須の引数を定義
    parser.add_argument("image_path", help="解析したい画像ファイルのパス")
    
    # コマンドライン引数を解析
    args = parser.parse_args()

    try:
        # 引数で受け取った画像パスを使って関数を実行
        run_gestalt_matcher_and_save_result(args.image_path)

    except ValueError as e:
        print(f"エラー: {e}")
        print(".envファイルを作成し、GESTALT_API_USERとGESTALT_API_PASSを設定してください。")
    except FileNotFoundError as e:
        print(f"エラー: {e}")
        print("指定された画像ファイルのパスが見つかりません。")
    except requests.exceptions.RequestException as e:
        print(f"APIリクエスト中にエラーが発生しました: {e}")
    except Exception as e:
        print(f"予期せぬエラーが発生しました: {e}")