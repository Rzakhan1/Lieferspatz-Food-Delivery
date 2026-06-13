import sqlite3
import json
from datetime import datetime

def checkifalreadyexists(user):
    connection = sqlite3.connect("lieferspatz.db", isolation_level=None) #Autocommit
    cursor = connection.cursor()
    cursor.execute("SELECT * FROM users WHERE Username=? ", (user, ))
    data = cursor.fetchone()
    #print(data)
    if data == None:
        return False
    return True

def checkifalreadyexists_res(name):
    connection = sqlite3.connect("lieferspatz.db", isolation_level=None) #Autocommit
    cursor = connection.cursor()
    cursor.execute("SELECT * FROM restaurants WHERE Name=? ", (name, ))
    data = cursor.fetchone()
    #print(data)
    if data == None:
        return False
    return True

def insertUSER(Username, Name, Address, Postcode, Password):
    
    connection = sqlite3.connect("lieferspatz.db", isolation_level=None) #Autocommit
    cursor = connection.cursor()
    cursor.execute("INSERT INTO users (Username,Name,Address,Postcode,Password) VALUES (?,?,?,?,?)", (Username, Name, Address, Postcode, Password))
    connection.commit
    ##print("inserted user")
    connection.close

def insertRES(Username, Name, Address, Postcode, Password, description, times):
    
    connection = sqlite3.connect("lieferspatz.db", isolation_level=None) #Autocommit
    cursor = connection.cursor()
    cursor.execute("INSERT INTO restaurants (Username,Name,Address,Postcode,Password,description,times) VALUES (?,?,?,?,?,?,?)", (Username, Name, Address, Postcode, Password, description, times))
    connection.commit
    ##print("inserted restaurant")
    connection.close

def insertItem(name, description, price, resid):
    connection = sqlite3.connect("lieferspatz.db", isolation_level=None) #Autocommit
    cursor = connection.cursor()
    cursor.execute("INSERT INTO items (ItemName,ItemDescription,restaurantid,Price) VALUES (?,?,?,?)" ,(name, description, resid, price, ) )
    connection.commit
    connection.close

def insertPostcode(code, resname):
    postcodes = getpostcodes(resname)
    if not postcodes == None:
        arr = postcodes
        arr.append(code)
        connection = sqlite3.connect("lieferspatz.db", isolation_level=None) #Autocommit
        cursor = connection.cursor()
        cursor.execute("UPDATE restaurants SET deliveryradius = ? WHERE Username = ?", (convarray(arr), resname, ))
        return
    arr = []                        ##if postcode field is null(newly created account)
    arr.append(code)
    connection = sqlite3.connect("lieferspatz.db", isolation_level=None) #Autocommit
    cursor = connection.cursor()
    cursor.execute("UPDATE restaurants SET deliveryradius = ? WHERE Username = ?", (convarray(arr), resname, ))
    return

def login_usr(user,password):
    connection = sqlite3.connect("lieferspatz.db", isolation_level=None) #Autocommit
    cursor = connection.cursor()
    cursor.execute("SELECT * FROM users WHERE Username=? ", (user, ))
    data = cursor.fetchone()
    connection.close
    if data == None: 
        return False
    if data[5] == password: #[password]
        return True    
    return False

def login_res(user, password):
    connection = sqlite3.connect("lieferspatz.db", isolation_level=None) #Autocommit
    cursor = connection.cursor()
    cursor.execute("SELECT * FROM restaurants WHERE Username=? ", (user, ))
    data = cursor.fetchone()
    connection.close
    if data == None: 
        return False
    if data[5] == password: #[password]
        return True    
    return False  

def getrestaurantlist(user):
    postcode = getuserpostcode(user)         # filters postcodes and times 
    connection = sqlite3.connect("lieferspatz.db", isolation_level=None) #Autocommit
    cursor = connection.cursor()                                                                   ##hh:mm     -   hh:mm
    cursor.execute("SELECT * FROM restaurants WHERE TIME('now', 'localtime') BETWEEN SUBSTR(times, 1, 5) AND SUBSTR(times, 7) AND ? IN (SELECT json_each.value FROM json_each(deliveryradius));",(postcode, ))
    reslist = cursor.fetchall()
    connection.close
    #print(reslist)
    return reslist

def getuserpostcode(user):
    connection = sqlite3.connect("lieferspatz.db", isolation_level=None) #Autocommit
    cursor = connection.cursor()
    cursor.execute("Select Postcode FROM users WHERE Username= ?", (user, ))
    data = cursor.fetchone()[0]
    connection.close
    return data

def getresname(username):
    connection = sqlite3.connect("lieferspatz.db", isolation_level=None) #Autocommit
    cursor = connection.cursor()
    cursor.execute("SELECT Name FROM restaurants WHERE Username = ?" ,(username, ))
    data = cursor.fetchone()
    connection.close
    return data

def getitems(res):  #returns items from a restaurant
    connection = sqlite3.connect("lieferspatz.db", isolation_level=None) #Autocommit
    cursor = connection.cursor()
    cursor.execute("SELECT ItemName, ItemDescription , Price FROM restaurants AS a INNER JOIN items AS b ON a.id = b.restaurantid WHERE a.name =?", (res, ) )
    itemlist = cursor.fetchall()
    connection.close
    return itemlist

def getitemnames(res): #returns only the names of items from a restaurant and price
    connection = sqlite3.connect("lieferspatz.db", isolation_level=None) #Autocommit
    cursor = connection.cursor()
    cursor.execute("SELECT ItemName, Price FROM restaurants AS a INNER JOIN items AS b ON a.id = b.restaurantid WHERE a.name =?", (res, ) )
    itemlist = cursor.fetchall()
    connection.close
    return itemlist

def getresname(username):
    connection = sqlite3.connect("lieferspatz.db", isolation_level=None) #Autocommit
    cursor = connection.cursor()
    cursor.execute("SELECT Name FROM restaurants WHERE Username = ?", (username, ))
    data = cursor.fetchone()
    connection.close
    return data

def getresid(res):
    connection = sqlite3.connect("lieferspatz.db", isolation_level=None) #Autocommit
    cursor = connection.cursor()
    cursor.execute("SELECT id FROM restaurants WHERE name=?", (res, ))
    data = cursor.fetchone()
    connection.close
    return data

def getusrid(usr):
    connection = sqlite3.connect("lieferspatz.db", isolation_level=None) #Autocommit
    cursor = connection.cursor()
    cursor.execute("SELECT id FROM users WHERE Username=?", (usr, ))
    data = cursor.fetchone()
    connection.close
    return data

def getusername(usr):
    connection = sqlite3.connect("lieferspatz.db", isolation_level=None) #Autocommit
    cursor = connection.cursor()
    cursor.execute("SELECT Name FROM users WHERE Username=?", (usr, ))
    data = cursor.fetchone()
    connection.close
    return data

def getuseraddress(usr):
    connection = sqlite3.connect("lieferspatz.db", isolation_level=None) #Autocommit
    cursor = connection.cursor()
    cursor.execute("SELECT Address FROM users WHERE Username=?", (usr, ))
    data = cursor.fetchone()
    connection.close
    return data

def getorderhisusr(usr):
    connection = sqlite3.connect("lieferspatz.db", isolation_level=None) #Autocommit
    cursor = connection.cursor()
    cursor.execute("SELECT * FROM orders AS a INNER JOIN users AS b ON a.userid = b.id WHERE b.Username=? AND Status IN ('new', 'accepted', 'delivered', 'declined') ORDER BY (CASE WHEN Status = 'new' THEN 1 WHEN Status = 'accepted' THEN 2 WHEN Status = 'delivered'THEN 3 WHEN Status = 'declined' THEN 4 ELSE 1 END), Time DESC;", (usr, ))
    data = cursor.fetchall()
    connection.close
    #print(data)
    return data

def getorderhis(usr):
    connection = sqlite3.connect("lieferspatz.db", isolation_level=None) #Autocommit
    cursor = connection.cursor()
    cursor.execute("SELECT * FROM orders AS a INNER JOIN restaurants AS b ON a.restaurantid = b.id WHERE b.Username=? AND Status IN ('new', 'accepted', 'delivered', 'declined') ORDER BY (CASE WHEN Status = 'new' THEN 1 WHEN Status = 'accepted' THEN 2 WHEN Status = 'delivered'THEN 3 WHEN Status = 'declined' THEN 4 ELSE 1 END), Time DESC;", (usr, ))
    data = cursor.fetchall()
    connection.close
    return data

def changestatus(status, id):
    connection = sqlite3.connect("lieferspatz.db", isolation_level=None) #Autocommit
    cursor = connection.cursor()
    cursor.execute("UPDATE orders SET Status =? WHERE id = ?", (status, int(id), ))
    connection.close
    return
 
def getpostcodes(resname):
    connection = sqlite3.connect("lieferspatz.db", isolation_level=None) #Autocommit
    cursor = connection.cursor()
    cursor.execute("SELECT deliveryradius FROM restaurants WHERE Username = ?", (resname, ))
    data = cursor.fetchone()[0]
    if not data == None or data == []:
        data = getarray(data)
    connection.close
    return data
        

def createorder(cart, resid, userid, total, name, address, note):
    convcart = convarray(cart)
    currenttime = gettime()
    connection = sqlite3.connect("lieferspatz.db", isolation_level=None) #Autocommit
    cursor = connection.cursor()
    cursor.execute("INSERT INTO orders (Itemlist,Status,Time,Total,restaurantid,userid,name,Address,note) VALUES (?,?,?,?,?,?,?,?,?)", (convcart, "new", currenttime, total, resid, userid, name, address, note) )
    print("order created")
    connection.close
    
def deleteitem(itemname, resid):
    connection = sqlite3.connect("lieferspatz.db", isolation_level=None) #Autocommit
    cursor = connection.cursor()
    cursor.execute("DELETE FROM items WHERE ItemName = ? AND restaurantid = ?", (itemname, resid, ))
    connection.close

def deletepostcode(code, resname):
    codes = getpostcodes(resname)
    codes.remove(code)
    arr = convarray(codes)
    connection = sqlite3.connect("lieferspatz.db", isolation_level=None) #Autocommit
    cursor = connection.cursor()
    cursor.execute("UPDATE restaurants SET deliveryradius = ? WHERE Username = ?", (arr, resname, ))
    connection.close
    return


def convarray(data):
    return json.dumps(data)

def getarray(data):
    #print("getarray data", data)
    return json.loads(data)

def gettime():
    currenttime = datetime.now()
    time = currenttime.strftime("%Y-%m-%d %H:%M:%S")
    return time
##storing delivery list in json format

##order history restaurant
#SELECT * FROM orders AS a INNER JOIN restaurants AS b ON a.restaurantid = b.id WHERE Status IN ('new', 'running', 'finish') ORDER BY (CASE WHEN Status = 'running' THEN 0 ELSE 1 END), Time DESC;
