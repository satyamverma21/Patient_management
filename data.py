import json
from config import FILE_PATH


def load_data():
    with open(FILE_PATH, "r") as f:
        data = json.load(f)
    return data


def save_data(data):
    with open(FILE_PATH, "w") as f:
        json.dump(data, f)


if __name__ == "__main__":
    print(load_data())
    ...
