# ForClassDBCLS

DBCLSの講義/演習で使用するスクリプト集です。
GestaltMatcher API や PubCaseFinder API を利用して、顔画像やHPO（Human Phenotype Ontology）情報から疾患予測を行います。

## 1. 準備

### コードのダウンロード

**方法A: Gitを使う場合（推奨）**
```bash
git clone https://github.com/708san/ForClassDBCLS.git
cd ForClassDBCLS
```

**方法B: ZIPでダウンロードする場合（Gitを使わない場合）**
1. GitHubページの緑色の「Code」ボタンをクリックし、「Download ZIP」を選択します。
2. ダウンロードしたZIPファイルを解凍します。
3. ターミナル（またはコマンドプロンプト）を開き、解凍したフォルダの中に移動します。
   ```bash
   # 例: ダウンロードフォルダに解凍した場合
   cd ~/Downloads/ForClassDBCLS-main
   ```

## 2. セットアップ (uv の導入)

このプロジェクトでは、Pythonのパッケージ管理に `uv` というツールを使用しています。
**事前に Python をインストールする必要はありません。** `uv` が必要なバージョンの Python を自動で用意してくれます。

### Step 1: uv のインストール

まだ `uv` をインストールしていない場合は、以下のコマンドでインストールしてください。

**Mac / Linux:**
```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

**Windows:**
PowerShellで以下を実行してください:
```powershell
powershell -c "irm https://astral.sh/uv/install.ps1 | iex"
```

※ インストール後、ターミナルを一度閉じて再起動するか、画面の指示に従ってパスを通してください。

### Step 2: 依存ライブラリのインストール

フォルダ内で以下のコマンドを実行すると、必要なライブラリが自動的にインストールされます。

```bash
uv sync
```

## 3. 環境変数の設定 (.env)

`GMrunner.py` (GestaltMatcher) を使用する場合は、APIの認証情報が必要です。
プロジェクトのルートディレクトリ（`GMrunner.py`がある場所）に `.env` という名前のファイルを作成し、以下のように記述してください。

**.env ファイルの内容:**
```text
GESTALT_API_USER="GMのAPIユーザ"
GESTALT_API_PASS="GMの えーびーあいパス"
```
※ `.env` ファイルに書くべき内容は聞いてください。

## 4. 使い方

コマンドの実行には `uv run` を頭につけます。

### 顔画像から疾患予測 (GMrunner.py)

GestaltMatcher API を使用して、顔画像から疾患を予測します。

**コマンド:**
```bash
uv run GMrunner.py 画像ファイルのパス
```

**実行例:**
```bash
uv run GMrunner.py ./img/355.jpg
```

実行すると、結果のJSONファイルが `GM_res` フォルダに保存され、上位5件の結果が画面に表示されます。

### HPO情報から疾患予測 (PCFrunner.py)

PubCaseFinder API を使用して、HPO (症状) のリストから疾患を予測します。
HPOのリストはセミコロン(`;`)区切りで、**必ず `'` (シングルクォーテーション) で囲んで**渡してください。(tsvのpresent_featuresカラムをコピペしたら大丈夫だと思います)

**コマンド:**
```bash
uv run PCFrunner.py 'HP:0000001;HP:0000002;...'
```

**実行例:**
```bash
uv run PCFrunner.py 'HP:0008897;HP:0001249;HP:0001263'
```

**オプション:**
- `--id`: 出力ファイル名を指定したい場合に使います。
  ```bash
  uv run PCFrunner.py --id patient_1 'HP:0008897;...'
  ```

実行すると、結果のJSONファイルが `PCF_res` フォルダに保存され、上位5件の結果が画面に表示されます。



## 6. (参考) uv を使わない場合の手順

`uv` を使わず、従来の `pip` と `venv` を使う場合の手順です。

### 1. Pythonの準備

Python 3.9 以上が必要です。すでにインストールされている場合はスキップしてください。

**Mac (Homebrew + pyenv を使う場合):**
```bash
# 1. pyenv のインストール
brew install pyenv

# 2. シェルの設定 (zshの場合)
echo 'export PYENV_ROOT="$HOME/.pyenv"' >> ~/.zshrc
echo '[[ -d $PYENV_ROOT/bin ]] && export PATH="$PYENV_ROOT/bin:$PATH"' >> ~/.zshrc
echo 'eval "$(pyenv init -)"' >> ~/.zshrc
source ~/.zshrc

# 3. Python のインストールと設定
pyenv install 3.9.18
pyenv global 3.9.18
python --version  # バージョンが表示されればOK
```

**Windows:**
[Python公式サイト](https://www.python.org/downloads/) からインストーラーをダウンロードして実行してください。
インストール時に **"Add Python to PATH"** にチェックを入れるのを忘れないでください。

### 2. 仮想環境の作成と有効化

**Mac / Linux:**
```bash
python -m venv .venv
source .venv/bin/activate
```

**Windows:**
```powershell
python -m venv .venv
.venv\Scripts\Activate
```

### 3. ライブラリのインストール
リポジトリに含まれる `requirements.txt` を使ってインストールします。

```bash
pip install -r requirements.txt
```

### 4. 実行
`uv run` の代わりに `python` コマンドを直接使います。

```bash
python GMrunner.py ./img/355.jpg
```
