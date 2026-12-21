import json
import os
import time

#It check for duplicates and segragate the data into three lists, Valid, InValid and Duplicate
# here Order -> is the record
# Order_id is the set() basically here we check do it exists or not
# rest three are the list
def checkDuplicates(order, order_id, validOrders, inValidOrders, dupliDrop):
    if order is None:
        return None

    
    if order["haveError"] is not None:
        inValidOrders.append(order)


    if order["haveError"] is None:
        if order["order_id"] not in order_id:
            order_id.add(order["order_id"])
            validOrders.append(order)
            

        elif order["order_id"] in order_id:
            order["Duplicated"] = True
            dupliDrop.append(order)

    return (validOrders, inValidOrders, dupliDrop)
        
# Simple Decorator for checking the total execution time of the complete file
def timer(function):
    def wrapper(*args, **kwargs):
        file_name = kwargs['fileName']
        start = time.time()
        result = function(*args, **kwargs)
        end = time.time()
        print(f"{file_name} took in {(end - start)*1000:.3f}ms for execution")
        return result
    return wrapper


#this file determine, the structure, and place an error flag to our order dict, do they have something missing, any datatype issue is there, constraints not matcing like this
def orderSegregator(order, Validation):
    status = True
    if order is None:
        return None
    
    if isinstance(order, dict):
        try:
            orderObject = Validation(**order)
            order['haveError'] = None

        except ValueError as e:
            error = e.errors()[0]["msg"]
            error = error.split(', ')[1]

            order['haveError'] = error
        
        return order


#It's exectuing the code, and we get two output None or Result, if None so nothing, if Result, then we have three values valid, invalid and duplicate
@timer
def executor(orderSegregator, orders, Validation, fileName):

    if isinstance(orders, dict):
        order_id = set()
        validOrders = []
        inValidOrders = []
        dupliDrop = []
        if orders is not None:
            order = orderSegregator(orders, Validation)
        else:
            orders = {"ISSUE" : "NO DATA IS SUPPLIED"}
            order = orderSegregator(orders, Validation)
        result = checkDuplicates(order = order, order_id = order_id, validOrders = validOrders, inValidOrders = inValidOrders, dupliDrop = dupliDrop)
       

        
        

    if isinstance(orders, list):
        order_id = set()
        validOrders = []
        inValidOrders = []
        dupliDrop = []
        for order in orders:
            if order is not None:
                order = orderSegregator(order, Validation)
            else:
                order = {"ISSUE" : "NO DATA IS SUPPLIED"}
                order = orderSegregator(order, Validation)
            result = checkDuplicates(order = order, order_id = order_id, validOrders = validOrders, inValidOrders = inValidOrders, dupliDrop = dupliDrop)
    

    if result is not None:
        valid = result[0]
        invalid = result[1]
        duplicated = result[2]
    
        for v in valid:
            try:
                del v['haveError']
                del v['Duplicated']
            except:
                pass


        for d in duplicated:
            try:
                if d['haveError'] is None:
                    del d['haveError']

                    del d['Duplicated']

            except:
                pass


        if len(valid) != 0:
            with open(f'./outputs/{fileName}/valid.json', 'w') as f:
                json.dump(valid,f)

        if len(invalid) !=0 :
            with open(f'./outputs/{fileName}/invalid.json', 'w') as f:
                json.dump(invalid,f)

        if len(duplicated) != 0:
            with open(f'./outputs/{fileName}/duplicated.json', 'w') as f:
                json.dump(duplicated,f)


        #valid order id's 
        valid_ids = [v['order_id'] for v in valid]

        #invalid ids
        invalid_ids = len(invalid)

            
        duplicated_ids = [d['order_id'] for d in duplicated]

       
        return (valid_ids, invalid_ids, duplicated_ids)

    else:
        return None

    

#this check whether the file is exectuable, and if it has any data or not, if yes then we can move ahead else, give error that is stored
def isExecutable(path):
    try:
        with open(path, 'r') as f:
            data = json.load(f)
        dataLen = len(data)
        return data, dataLen

    except Exception as e:
        return e, 0

