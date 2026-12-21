import json
from model import Model
from utils import checkDuplicates, orderSegregator, executor, isExecutable
from pathlib import Path
import os
import shutil


root = r"./data/"
files = os.listdir(root)


failed_transactions = dict()

#cleaning the output directory first
output_path = "./outputs"
if os.path.exists(output_path):
    shutil.rmtree(output_path)

#recreating the output director
os.mkdir(output_path)

#Folder Based Execution Began

for file in files:

    dataPath = f"{root}/{file}"
    fileName = Path(dataPath).stem

    #Determine do we have to run the file or not
    orders, dataLen = isExecutable(dataPath)

    if dataLen > 0:
    
        os.makedirs(f"./outputs/{fileName}",exist_ok=True)

        result = executor(orderSegregator= orderSegregator, orders= orders, Validation= Model, fileName = fileName)

        if result is not None:
            validOrders = result[0]
            inValidOrders = result[1]
            duplicatedOrders = result[2]

            valid_order_count = len(validOrders)
            invalid_order_count = inValidOrders
            duplicated_order_count = len(duplicatedOrders)

            totalOrders = valid_order_count + invalid_order_count + duplicated_order_count
        
            record_validation_summary = f"{totalOrders}/ {valid_order_count} /{invalid_order_count}/ {duplicated_order_count}"
            quality_score = f"{(float(valid_order_count)/float(totalOrders))*100:.2f}%"



            duplicated_orders = [d for d in duplicatedOrders]


            final_report = {
                "Total Orders" : totalOrders,
                "Valid Orders" : valid_order_count,
                "Rejected Orders Count" : invalid_order_count,
                "Duplicated Orders Count" : duplicated_order_count,
                "Record Validation Summary" : record_validation_summary,
                "Quality Score" : quality_score,
                "Rejected Orders" : inValidOrders,
                "Duplicated Orders" : duplicated_orders
            }

            with open(f"./outputs/{fileName}/report.json", "w") as f:
                json.dump(final_report, f)

            print("-------------------------------------------------------")
        else:
            print("data is None")

    else:
        
        #Failed Transactions
        failed_transactions[f"{fileName}"] = str(orders)

#saving our failed transactions   
with open(f"./outputs/failed.json", "w") as f:
    json.dump(failed_transactions, f)


    