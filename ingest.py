import csv

# LOAD stores.csv
stores = []
with open("stores.csv", mode="r", encoding="utf-8") as file:
    reader = csv.DictReader(file)

    for row in reader:
        stores.append(row)

print("STORES DATA:")
for row in stores[:3]:
    print(row)


# LOAD products.csv
products = []
with open("products.csv", mode="r", encoding="utf-8") as file:
    reader = csv.DictReader(file)

    for row in reader:
        products.append(row)

print("\nPRODUCTS DATA:")
for row in products[:3]:
    print(row)


# LOAD sales.csv
sales = []