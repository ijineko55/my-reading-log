from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from models import Book, Excerpt, Tag # 先ほど作ったmodels.pyからクラスを読み込む

# データベースへの接続（echo=Falseにして、裏で走るSQLのログを非表示にします）
engine = create_engine("sqlite:///my_knowledge_base.db", echo=False)

# セッション（データベースとの通信の窓口）を開く
with Session(engine) as session:
    
    # ==========================================
    # 1. データの作成（INSERT）
    # ==========================================
    
    # オブジェクトとして「本」を作成
    book1 = Book(
        isbn="978-4822285148", 
        title="人月の神話", 
        author="フレデリック・P・ブルックス・Jr", 
        publisher="丸善出版"
    )
    
    # オブジェクトとして「タグ」を作成
    tag1 = Tag(name="プロジェクト管理")
    tag2 = Tag(name="技術的負債")
    
    # オブジェクトとして「抽出（読書メモ）」を作成
    excerpt1 = Excerpt(
        page_number=15,
        quote_text="遅れているソフトウェアプロジェクトへの要員追加は、プロジェクトをさらに遅らせるだけである。",
        my_comment="VSSを使い続けるウチの会社の根本的なボトルネックにも通じる法則だ。"
    )
    
    # 【ORMの真骨頂】オブジェクト同士を「リストへの追加(append)」で紐付ける
    excerpt1.tags.append(tag1)
    excerpt1.tags.append(tag2)
    book1.excerpts.append(excerpt1)
    
    # データベースに登録し、確定（コミット）する
    session.add(book1)
    session.commit()
    
    print("--- データの登録(INSERT)が完了しました ---\n")


    # ==========================================
    # 2. データの取得（SELECT と JOIN）
    # ==========================================
    
    # IDが1の本を取得する
    saved_book = session.get(Book, 1)
    
    print(f"【書籍名】: {saved_book.title} ({saved_book.author})")
    
    # その本に紐づく抽出データをループで回す（ここで自動的に裏でJOINが走る）
    for exc in saved_book.excerpts:
        print(f"  [P.{exc.page_number} の引用]: {exc.quote_text}")
        print(f"  [自分のメモ]: {exc.my_comment}")
        
        # 抽出データに紐づくタグを取得する（ここでも中間テーブルを経由したJOINが自動で走る）
        tag_names = [t.name for t in exc.tags]
        print(f"  [付与されたタグ]: {', '.join(tag_names)}\n")