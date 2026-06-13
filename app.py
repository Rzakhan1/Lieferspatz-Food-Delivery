from flask import Flask, render_template, request, session, redirect, url_for,  jsonify,  Response
import dbHandler

import sqlite3

app = Flask(__name__)
app.secret_key="awe"

@app.route("/", methods=["POST", "GET"])
def home():
    if request.method=='POST':
        username = request.form['Username_input']
        name = request.form['Name_input']
        address = request.form['Address_input']
        postcode = request.form['Postcode_input']
        password =request.form['Password_input']
        if not dbHandler.checkifalreadyexists(username):
            dbHandler.insertUSER(username, name, address, postcode, password)
            return render_template("register.html", complete="REGISTERED User")
        return render_template("register.html", complete="username already exists")
    return render_template("register.html")

@app.route("/registerrestaurant", methods=["POST", "GET"])
def registerrestaurant():
    if request.method=='POST':
        username = request.form['Username_input']
        name = request.form['Name_input']
        address = request.form['Address_input']
        postcode = request.form['Postcode_input']
        password =request.form['Password_input']
        description = request.form['description_input']
        times = request.form['times_input']
        if not dbHandler.checkifalreadyexists(username):
            if not dbHandler.checkifalreadyexists_res(name):
                dbHandler.insertRES(username, name, address, postcode, password, description, times)
                return render_template("registerrestaurant.html", complete="REGISTERED Restaurant")
        return render_template("registerrestaurant.html", complete="username/name already exists")
    return render_template("registerrestaurant.html")

@app.route("/loginuser", methods=["POST", "GET"])
def loginuser():
    if "user" in session:
        return redirect(url_for("user"))        #already logged in 

    if request.method == "POST":
        session.pop("restaurant", None)
        user = request.form['Username_input']
        password = request.form['Password_input']
        if dbHandler.login_usr(user, password):           ##successfull login
            session["user"] = user
            return redirect(url_for("restaurantlist"))
        else:
            return render_template("loginuser.html", Failed="failed login")
    return render_template("loginuser.html")

@app.route("/loginrestaurant", methods=["POST", "GET"])
def loginrestaurant():
    if "restaurant" in session:
        return redirect(url_for("restaurant"))            ##already logged in
    if request.method == "POST":
        session.pop("user", None)
        user = request.form['Username_input']
        password = request.form['Password_input']
        if dbHandler.login_res(user, password):           ##successfull login
            session["restaurant"] = user
            return redirect(url_for("restaurant", Username=user))
        else:   
           return render_template("loginrestaurant.html", Failed="failed login")
    return render_template("loginrestaurant.html")

@app.route("/user")
def user():
    if "user" in session:
     user = session["user"]
     return redirect("/orderhistory/"+ user)
    return redirect(url_for("loginuser"))               #not logged in 

@app.route("/restaurant")
def restaurant():
    if "restaurant" in session:
        user = session["restaurant"]
        return render_template("restaurant.html", Username=user)
    return redirect(url_for("loginrestaurant"))         #not logged in 

@app.route("/additempost")
def additempost():
    if "restaurant" in session:
        user = session["restaurant"]
        resname = dbHandler.getresname(user)[0]
        data = dbHandler.getitems(resname)
        postcodes = dbHandler.getpostcodes(user)
        if postcodes == None:
            postcodes = []
        return render_template("additempost.html", Username=user, items = data, resname = resname,postcodes = postcodes)


@app.route("/restaurantlist")
def restaurantlist():
    if "user" in session:
     user = session["user"]
     restaurantlist = dbHandler.getrestaurantlist(user)
     return render_template("restaurantlist.html", Username=user, restaurants=restaurantlist)
    return redirect(url_for("loginuser"))

@app.route("/logout")
def logout():
    session.pop("resid", None)
    session.pop("cart", None)
    session.pop("restaurant", None)
    session.pop("user", None)
    session.pop("total", None)
    return redirect(url_for("home"))

@app.route("/menu/<res>", methods=["POST", "GET"])
def menu(res):
    if not "user" in session:
        return redirect(url_for("loginuser"))
    
    if request.method == "POST":
        itemlist = dbHandler.getitemnames(res)
        shoppingcart = []
        i = 0
        for item in itemlist:
            i += 1
            amount = request.form['item'+str(i)]        
            if not int(amount) == 0 :
                itemdata = [item[0], item[1], amount] #[name, price ,amount]
                shoppingcart.append(itemdata)
        session["cart"] = shoppingcart
        session["resid"] = dbHandler.getresid(res)[0]
        #print("current session: ",session)
        return redirect(url_for('checkout'))##Response(status=204) #does not reload/redirect page
        pass

    itemlist = dbHandler.getitems(res)
    return render_template("menu.html",resname= res, items= itemlist)

@app.route("/checkout", methods=["POST", "GET"])
def checkout():
    if request.method == "POST":
        resid = session['resid']
        user = session["user"]
        userid = dbHandler.getusrid(user)[0]
        username = dbHandler.getusername(user)[0] ## gets name of user
        useraddress = dbHandler.getuseraddress(user)[0]
        shoppingcart = session['cart']
        total = session['total']
        note = request.form['note']
        dbHandler.createorder(shoppingcart, resid, userid, f'{total:.2f}', username, useraddress, note)
        return redirect(url_for("user"))
      
    if "user" in session:
        user = session["user"]
        shoppingcart = session['cart']
        total = 0
        for item in shoppingcart:
            total = round(total +round(float(item[1])*int(item[2]), 2), 2)
            #string with two decimal(trailing zeros)
        session['total'] = total
        return render_template("checkout.html", Username=user, Total = f'{total:.2f}',cart = shoppingcart)
    

    return redirect(url_for("loginuser"))

@app.route("/orderhistory/<usr>")
def orderhistory(usr):
    if "user" in session:
        data = dbHandler.getorderhisusr(usr)

        #formatting items
        new_data = []
        for item in data:
            menu_items = eval(item[1])
            sdata = ""
            for menu_item in menu_items:
                sdata += f"[Name: {menu_item[0]} Price: {menu_item[1]} Amount: {menu_item[2]}]"
            new_item = item[:1] + (sdata,) + item[2:]
            new_data.append(new_item)
        data = new_data

        return render_template("orderhistory.html", Username = usr, data = data, restaurant = False)
    if "restaurant" in session:
        data = dbHandler.getorderhis(usr)
        
        #formatting items
        new_data = []
        for item in data:
            menu_items = eval(item[1])
            sdata = ""
            for menu_item in menu_items:
                sdata += f"[Name: {menu_item[0]} Price: {menu_item[1]} Amount: {menu_item[2]}]"
            new_item = item[:1] + (sdata,) + item[2:]
            new_data.append(new_item)
        data = new_data

        return render_template("orderhistory.html", Username = usr, data = data,restaurant = True)
    return redirect(url_for("home"))

@app.route('/delete_item', methods=['POST'])
def delete_item():
    itemname = request.form['itemname']
    cart = session['cart']
    #print(itemname)
    for item in cart:           #search for item in cart
        if item[0] == itemname:
            cart.remove(item)
            session['cart'] = cart  #new cart
            return jsonify({'status': 'success'})
    return jsonify({'status': 'error', 'message': 'error'})

@app.route("/delete_item_res", methods=['POST'])
def delete_item_res():
    itemname = request.form['itemname']
    resname =request.form['resname']
    resid = dbHandler.getresid(resname)[0]
    dbHandler.deleteitem(itemname, resid)
    return jsonify({'status': 'success'})
    

@app.route("/delete_postcode", methods=['POST'])
def delete_postcode():
    postcode = request.form['postcode']
    resname = session['restaurant']
    dbHandler.deletepostcode(postcode, resname)
    return jsonify({'status': 'success'})
    

@app.route("/add_item", methods=['POST'])
def add_item():
    data = request.form.to_dict()
    name = data['Name']
    description = data['Description']
    price = data['Price']
    resname = dbHandler.getresname(session['restaurant'])[0]
    resid = dbHandler.getresid(resname)[0]
    dbHandler.insertItem(name, description, price, resid)
    return jsonify({'status': 'success'})
    pass

@app.route("/add_postcode", methods=['POST'])
def add_postcode():
    data = request.form.to_dict()
    code = data['Code']
    username = session['restaurant']
    dbHandler.insertPostcode(code,username )
    return jsonify({'status': 'success'})

@app.route("/deliver_order", methods=['POST'])
def deliver_order():
    data = request.form.to_dict()
    id = data['id']
    dbHandler.changestatus("delivered", id)
    return jsonify({'status': 'success'})

@app.route("/accepted_order", methods=['POST'])
def accepted_order():
    data = request.form.to_dict()
    id = data['id']
    dbHandler.changestatus("accepted", id)
    return jsonify({'status': 'success'})

@app.route("/declined_order", methods=['POST'])
def declined_order():
    data = request.form.to_dict()
    id = data['id']
    dbHandler.changestatus("declined", id)
    return jsonify({'status': 'success'})
