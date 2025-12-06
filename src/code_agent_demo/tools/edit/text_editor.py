"""
文本编辑器工具模块 - 供 AI Coding Agent 使用

本模块提供了 TextEditor 类，用于文件的查看、创建、字符串替换和插入操作。
这些功能通过 tool.py 中的 text_editor_tool 函数暴露给 AI Agent。

Coding Agent 调用方式：
----------------------

AI Agent 通过 LangChain 的 tool 机制调用 text_editor_tool，该工具支持以下命令：

1. **view** - 查看文件内容（面向用户，行号从 1 开始）
   调用示例：
   text_editor_tool(
       command="view",
       path="/absolute/path/to/file.py",
       view_range=[1, 10]  # 可选：查看第 1-10 行，-1 表示到文件末尾
   )

2. **create** - 创建新文件（如果文件已存在则覆盖）
   调用示例：
   text_editor_tool(
       command="create",
       path="/absolute/path/to/new_file.py",
       file_text="print('Hello, World!')"
   )

3. **str_replace** - 字符串替换（替换文件中所有匹配的字符串）
   调用示例：
   text_editor_tool(
       command="str_replace",
       path="/absolute/path/to/file.py",
       old_str="old code",
       new_str="new code"  # 如果为 None，则删除 old_str
   )
   注意：old_str 必须唯一，否则替换会失败。建议提供更多上下文使其唯一。

4. **insert** - 在指定行后插入文本（面向程序，行号从 0 开始）
   调用示例：
   text_editor_tool(
       command="insert",
       path="/absolute/path/to/file.py",
       insert_line=5,  # 在第 5 行后插入（0 表示文件开头）
       new_str="new line of code"
   )

重要说明：
- 所有路径必须是绝对路径（以 / 开头）
- view 命令的行号是 1-based（用户友好）
- insert 命令的行号是 0-based（编程习惯）
- str_replace 如果 old_str 不唯一会失败，建议先 view 查看文件内容
"""

from pathlib import Path
from typing import Literal

# 定义支持的命令类型
TextEditorCommand = Literal[
    "view",        # 查看文件内容
    "create",      # 创建/覆盖文件
    "str_replace", # 字符串替换
    "insert",      # 插入文本
]


class TextEditor:
    """A standalone text editor tool for AI agents to interact with files.

    This tool allows viewing, creating, and editing files with proper error handling
    and suggestions to help AI agents learn from mistakes.
    """

    def validate_path(self, command: TextEditorCommand, path: Path):
        """验证路径是否为绝对路径。

        所有文件操作都需要绝对路径，这是为了确保 AI Agent 能够准确操作文件。

        Args:
            command: 要执行的命令。
            path: 文件或目录的路径。

        Raises:
            ValueError: 如果路径不是绝对路径。
        """
        if not path.is_absolute():
            suggested_path = Path("") / path
            raise ValueError(
                f"The path {path} is not an absolute path, it should start with `/`. Do you mean {suggested_path}?"
            )

    def view(self, path: Path, view_range: list[int] | None = None):
        """查看文件内容，带行号显示（面向用户，行号从 1 开始）。

        这是 AI Agent 最常用的命令，用于查看文件内容以便进行后续编辑。
        输出格式类似 `cat -n`，每行前面显示行号。

        Args:
            path: 文件的绝对路径。
            view_range: 可选的行范围 [start, end]。
                - 行号从 1 开始（用户友好）
                - end 为 -1 表示读取到文件末尾
                - 例如 [1, 10] 表示查看第 1-10 行

        Returns:
            str: 带行号的文件内容。

        Raises:
            ValueError: 如果文件不存在、不是文件、或 view_range 无效。
        """
        # 验证文件存在且是文件
        if not path.exists():
            raise ValueError(f"File does not exist: {path}")

        if not path.is_file():
            raise ValueError(f"Path is not a file: {path}")

        # 读取文件内容
        file_content = self.read_file(path)
        init_line = 1
        
        # 如果指定了行范围，进行切片
        if view_range:
            # 验证 view_range 格式
            if len(view_range) != 2 or not all(isinstance(i, int) for i in view_range):
                raise ValueError(
                    "Invalid `view_range`. It should be a list of two integers."
                )
            
            file_lines = file_content.split("\n")
            n_lines_file = len(file_lines)
            init_line, final_line = view_range

            # 验证起始行号（必须 >= 1 且 <= 文件总行数）
            if init_line < 1 or init_line > n_lines_file:
                raise ValueError(
                    f"Invalid `view_range`: {view_range}. The start line `{init_line}` should be within the range of lines in the file: {[1, n_lines_file]}"
                )

            # 验证结束行号
            if final_line != -1 and (
                final_line < init_line or final_line > n_lines_file
            ):
                # 如果结束行超过文件行数，自动调整到文件末尾
                if final_line > n_lines_file:
                    final_line = n_lines_file
                else:
                    raise ValueError(
                        f"Invalid `view_range`: {view_range}. The end line `{final_line}` should be -1 or "
                        f"within the range of lines in the file: {[init_line, n_lines_file]}"
                    )

            # 根据行范围切片文件内容
            if final_line == -1:
                # -1 表示读取到文件末尾
                file_content = "\n".join(file_lines[init_line - 1 :])
            else:
                # 切片到指定行（注意 Python 索引从 0 开始，所以 init_line - 1）
                file_content = "\n".join(file_lines[init_line - 1 : final_line])

        # 返回带行号的内容
        return self._content_with_line_numbers(file_content, init_line=init_line)

    def str_replace(self, path: Path, old_str: str, new_str: str | None):
        """字符串替换：替换文件中所有匹配的字符串。

        这是 AI Agent 进行代码编辑的主要方式。通过精确匹配字符串来替换代码。
        
        重要提示：
        - old_str 必须足够唯一，如果文件中有多个相同的 old_str，替换会失败
        - 建议先使用 view 查看文件，然后提供包含更多上下文的 old_str 使其唯一
        - 例如：不要只匹配 "def func"，应该匹配 "    def func():\n        pass"

        Args:
            path: 文件的绝对路径。
            old_str: 要替换的字符串。必须唯一匹配，否则操作会失败。
            new_str: 替换后的新字符串。如果为 None，则删除 old_str。

        Returns:
            int: 替换的次数（通常应该是 1，表示唯一匹配）。

        Raises:
            ValueError: 如果文件不存在、不是文件、或 old_str 未找到。
        """
        # 验证文件存在且是文件
        if not path.exists():
            raise ValueError(f"File does not exist: {path}")

        if not path.is_file():
            raise ValueError(f"Path is not a file: {path}")

        # 读取文件内容
        file_content = self.read_file(path)

        # 检查 old_str 是否存在于文件中
        if old_str not in file_content:
            raise ValueError(f"String not found in file: {path}")

        # 执行替换（如果 new_str 为 None，则删除 old_str）
        if new_str is None:
            new_str = ""

        new_content = file_content.replace(old_str, new_str)

        # 统计替换次数（用于返回结果信息）
        occurrences = file_content.count(old_str)

        # 将修改后的内容写回文件
        self.write_file(path, new_content)

        return occurrences

    def insert(self, path: Path, insert_line: int, new_str: str):
        """在指定行后插入文本（面向程序，行号从 0 开始）。

        这是 AI Agent 在文件中插入新代码的方式。
        注意：行号是 0-based（编程习惯），与 view 命令的 1-based 不同。

        插入逻辑：
        - insert_line = 0：在文件开头插入
        - insert_line = n：在第 n 行后插入（n 从 0 开始）
        - 例如：insert_line=5 表示在第 5 行后插入（即新行成为第 6 行）

        Args:
            path: 要修改的文件的绝对路径。
            insert_line: 插入位置的行号（0-based）。
                - 0 表示在文件开头插入
                - n 表示在第 n 行后插入
            new_str: 要插入的文本。

        Raises:
            ValueError: 如果文件不存在、不是文件、或 insert_line 无效。
        """
        # 验证文件存在且是文件
        if not path.exists():
            raise ValueError(f"File does not exist: {path}")

        if not path.is_file():
            raise ValueError(f"Path is not a file: {path}")

        # 读取文件内容并按行分割
        file_content = self.read_file(path)
        lines = file_content.splitlines()

        # 验证 insert_line 的有效性
        if insert_line < 0:
            raise ValueError(
                f"Invalid insert_line: {insert_line}. Line number must be >= 0."
            )

        if insert_line > len(lines):
            raise ValueError(
                f"Invalid insert_line: {insert_line}. Line number cannot be greater than the number of lines in the file ({len(lines)})."
            )

        # 执行插入操作
        if insert_line == 0:
            # 在文件开头插入
            lines.insert(0, new_str)
        else:
            # 在指定行后插入（insert_line 是 0-based 索引）
            lines.insert(insert_line, new_str)

        # 将行重新合并为文件内容
        new_content = "\n".join(lines)

        # 将修改后的内容写回文件
        self.write_file(path, new_content)

    def read_file(self, path: Path):
        """Read the content of a file.

        Args:
            path: The path to the file to read.

        Returns:
            str: The file content.

        Raises:
            ValueError: If file cannot be read.
        """
        try:
            return path.read_text()
        except Exception as e:
            raise ValueError(f"Error reading {path}: {e}")

    def write_file(self, path: Path, content: str):
        """Write content to a file.

        Args:
            path: The path to the file to write.
            content: The content to write.

        Raises:
            ValueError: If file cannot be written.
        """
        try:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(content)
        except Exception as e:
            raise ValueError(f"Error writing to {path}: {e}")

    def _content_with_line_numbers(
        self,
        file_content: str,
        init_line: int = 1,
    ):
        lines = file_content.splitlines()
        lines = [f"{i + init_line:>3} {line}" for i, line in enumerate(lines)]
        file_content = "\n".join(lines)
        return file_content
