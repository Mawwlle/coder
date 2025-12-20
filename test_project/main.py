# File which changed by MAS
# Task: Добавь логирование в функцию main в app/main.py
import os
import logging

logging.basicConfig(level=logging.INFO)


def main() -> list[str]:
    logging.info("Starting main function")
    current_dir = os.getcwd()
    logging.info(f"Current directory: {current_dir}")
    
    result = os.listdir(".")
    logging.info(f"Found {len(result)} items")
    return result


if __name__ == "__main__":
    main()


# Исходный файл
# import os
 
# def main() -> list[str]:    
#   return os.listdir(".")
