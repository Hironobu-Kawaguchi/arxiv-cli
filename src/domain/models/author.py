"""
著者モデル

ArXiv論文の著者情報を表現するドメインモデル。
著者名とその他の関連情報を管理する。
"""

from dataclasses import dataclass
from typing import Optional


@dataclass(frozen=True)
class Author:
    """
    論文著者を表すドメインモデル

    ArXiv APIから取得される著者情報を構造化して保持する。
    不変オブジェクトとして設計されており、一度作成後は変更できない。

    Attributes:
        name: 著者名（必須）
        affiliation: 所属機関（オプション）
        email: メールアドレス（オプション）
        orcid: ORCID識別子（オプション）
    """

    name: str
    affiliation: Optional[str] = None
    email: Optional[str] = None
    orcid: Optional[str] = None

    def __post_init__(self) -> None:
        """
        オブジェクト初期化後の検証処理

        Raises:
            ValueError: 著者名が空または無効な場合
        """
        if not self.name or not self.name.strip():
            raise ValueError("著者名は必須です")

        # 著者名の正規化（前後の空白除去）
        object.__setattr__(self, "name", self.name.strip())

    def get_display_name(self) -> str:
        """
        表示用の著者名を取得する

        所属機関がある場合は「名前 (所属)」形式で返す。

        Returns:
            表示用著者名文字列
        """
        if self.affiliation:
            return f"{self.name} ({self.affiliation})"
        return self.name

    def get_short_name(self) -> str:
        """
        短縮形の著者名を取得する

        姓名が含まれる場合、姓と名の頭文字を組み合わせた形式を返す。
        例: "John Smith" -> "Smith, J."

        Returns:
            短縮形著者名文字列
        """
        name_parts = self.name.split()
        if len(name_parts) >= 2:
            # 最後の部分を姓、最初の部分の頭文字を名として扱う
            family_name = name_parts[-1]
            given_initial = name_parts[0][0].upper() if name_parts[0] else ""
            return f"{family_name}, {given_initial}."
        return self.name

    def has_contact_info(self) -> bool:
        """
        連絡先情報（メールアドレスまたはORCID）があるかどうかを確認する

        Returns:
            True: 連絡先情報がある場合
            False: 連絡先情報がない場合
        """
        return bool(self.email or self.orcid)

    def __str__(self) -> str:
        """文字列表現を返す"""
        return self.get_display_name()

    def __repr__(self) -> str:
        """デバッグ用の文字列表現を返す"""
        return f"Author(name='{self.name}', affiliation='{self.affiliation}')"
