"""File reading and writing tool."""

import os
from typing import Optional


class FileTool:
    """
    Simple file I/O tool for reading documents and templates.
    """

    def read(self, file_path: str) -> Optional[str]:
        """
        Read a file and return its contents.

        Args:
            file_path: Path to the file

        Returns:
            File contents as string, or None if error
        """
        try:
            with open(file_path, "r", encoding="utf-8") as f:
                return f.read()
        except FileNotFoundError:
            print(f"File not found: {file_path}")
            return None
        except Exception as e:
            print(f"Error reading file {file_path}: {e}")
            return None

    def write(self, file_path: str, content: str) -> bool:
        """
        Write content to a file.

        Args:
            file_path: Path to the file
            content: Content to write

        Returns:
            True if successful, False otherwise
        """
        try:
            # Create directory if it doesn't exist
            directory = os.path.dirname(file_path)
            if directory:
                os.makedirs(directory, exist_ok=True)

            with open(file_path, "w", encoding="utf-8") as f:
                f.write(content)
            return True

        except Exception as e:
            print(f"Error writing file {file_path}: {e}")
            return False

    def append(self, file_path: str, content: str) -> bool:
        """
        Append content to a file.

        Args:
            file_path: Path to the file
            content: Content to append

        Returns:
            True if successful, False otherwise
        """
        try:
            with open(file_path, "a", encoding="utf-8") as f:
                f.write(content)
            return True

        except Exception as e:
            print(f"Error appending to file {file_path}: {e}")
            return False

    def exists(self, file_path: str) -> bool:
        """
        Check if a file exists.

        Args:
            file_path: Path to the file

        Returns:
            True if file exists, False otherwise
        """
        return os.path.exists(file_path)

    def list_dir(self, dir_path: str) -> list:
        """
        List files in a directory.

        Args:
            dir_path: Path to directory

        Returns:
            List of filenames
        """
        try:
            return os.listdir(dir_path)
        except Exception as e:
            print(f"Error listing directory {dir_path}: {e}")
            return []
