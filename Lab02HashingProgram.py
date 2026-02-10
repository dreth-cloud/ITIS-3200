import os
import json
import hashlib

HASH_FILE = "hashes.json"


def hash_file(filepath):
    sha = hashlib.sha256()
    with open(filepath, "rb") as f:
        while True:
            data = f.read(4096)
            if not data:
                break
            sha.update(data)
    return sha.hexdigest()


def traverse_directory(directory):
    table = {}
    for root, _, files in os.walk(directory):
        for name in files:
            path = os.path.join(root, name)
            if name == HASH_FILE:
                continue
            try:
                table[path] = hash_file(path)
            except Exception:
                table[path] = "ERROR"
    return table


def generate_table(directory):
    table = traverse_directory(directory)
    output = []
    for path, h in table.items():
        output.append({"filepath": path, "hash": h})
    with open(os.path.join(directory, HASH_FILE), "w") as f:
        json.dump(output, f, indent=2)
    print("Hash table generated.")


def load_table(directory):
    with open(os.path.join(directory, HASH_FILE), "r") as f:
        data = json.load(f)
    return {item["filepath"]: item["hash"] for item in data}


def validate_hash(directory):
    try:
        old_table = load_table(directory)
    except FileNotFoundError:
        print("No hash table found. Generate one first.")
        return

    new_table = traverse_directory(directory)

    old_files = set(old_table.keys())
    new_files = set(new_table.keys())

    for path in old_files & new_files:
        if old_table[path] == new_table[path]:
            print(f"{path} hash is valid")
        else:
            print(f"{path} hash is invalid")

    for path in new_files - old_files:
        print(f"NEW FILE ADDED: {path}")

    for path in old_files - new_files:
        print(f"FILE DELETED: {path}")


def main():
    print("1) Generate new hash table")
    print("2) Verify hashes")
    choice = input("Choose option: ")
    directory = input("Enter directory path: ")

    if not os.path.isdir(directory):
        print("Invalid directory.")
        return

    if choice == "1":
        generate_table(directory)
    elif choice == "2":
        validate_hash(directory)
    else:
        print("Invalid option.")


main()
