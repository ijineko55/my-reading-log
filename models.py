from typing import List, Optional
from sqlalchemy import create_engine, ForeignKey, String, Text, Table, Column
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship

# すべてのテーブルの親となる基本クラス
class Base(DeclarativeBase):
    pass

# 【多対多の中間テーブル】抽出データとタグの紐付け
# 中間テーブルはクラスではなく、Tableオブジェクトとして定義するのが一般的です
excerpt_tags = Table(
    "excerpt_tags",
    Base.metadata,
    Column("excerpt_id", ForeignKey("excerpts.id"), primary_key=True),
    Column("tag_id", ForeignKey("tags.id"), primary_key=True),
)

# 1. 書籍マスタ
class Book(Base):
    __tablename__ = "books"
    
    # SQLAlchemy 2.0のモダンな書き方（型ヒントを使って厳格に定義します）
    id: Mapped[int] = mapped_column(primary_key=True)
    isbn: Mapped[Optional[str]] = mapped_column(String(13), unique=True)
    title: Mapped[str] = mapped_column(String(255))
    author: Mapped[Optional[str]] = mapped_column(String(100))
    publisher: Mapped[Optional[str]] = mapped_column(String(100))

    # 【ORMの魔法】「この本には複数の抽出データ（excerpts）が紐づく」という関係性の定義
    excerpts: Mapped[List["Excerpt"]] = relationship(back_populates="book")


# 2. 抽出と思考
class Excerpt(Base):
    __tablename__ = "excerpts"
    
    id: Mapped[int] = mapped_column(primary_key=True)
    book_id: Mapped[int] = mapped_column(ForeignKey("books.id"))
    page_number: Mapped[Optional[int]]
    quote_text: Mapped[str] = mapped_column(Text)
    my_comment: Mapped[Optional[str]] = mapped_column(Text)

    # リレーションの定義（Bookとの関係、Tagとの関係）
    book: Mapped["Book"] = relationship(back_populates="excerpts")
    tags: Mapped[List["Tag"]] = relationship(secondary=excerpt_tags, back_populates="excerpts")


# 3. タグマスタ
class Tag(Base):
    __tablename__ = "tags"
    
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(50), unique=True)

    # リレーションの定義
    excerpts: Mapped[List["Excerpt"]] = relationship(secondary=excerpt_tags, back_populates="tags")


# ==========================================
# データベースの作成と実行
# ==========================================
if __name__ == "__main__":
    # まずは環境構築ゼロですぐ動く「SQLite」を使ってローカルにファイルを作成します。
    # ※MySQLに繋ぐ場合は、この1行を以下のように書き換えるだけで全テーブルが移行されます。
    # engine = create_engine("mysql+pymysql://ユーザー名:パスワード@localhost/データベース名")
    
    engine = create_engine("sqlite:///my_knowledge_base.db", echo=True)
    
    # 定義したクラスを元に、データベース上にテーブルを物理作成する命令
    Base.metadata.create_all(engine)
    print("テーブルの作成が完了しました。")