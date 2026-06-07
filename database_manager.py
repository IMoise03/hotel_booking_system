import sqlite3
def create_connection():
    try:
        conn = sqlite3.connect("database/hotel.db")
        print("Database connected successfully!")
        return conn

    except sqlite3.Error as e:
        print("Database connection failed:", e)
        return None


def create_customers_table():
    conn = create_connection()
    if conn:
        cursor = conn.cursor()
        cursor.execute('''
                       CREATE TABLE IF NOT EXISTS customers (
                       CustomerID INTEGER PRIMARY KEY AUTOINCREMENT,
                       Name TEXT NOT NULL,
                       Phone TEXT NOT NULL,
                       Email TEXT NOT NULL,
                       Address TEXT NOT NULL)''')
        conn.commit()
        conn.close()
        print("Customers table created successfully!")
        return True
    else:
        print("Failed to create customers table.")
        return False

def add_customer():
    conn = create_connection()
    if conn:
        cursor = conn.cursor()
        while True:
            name = input("Enter customer name: ")
            if name == "":
                print("Customer name cannot be empty. Please enter a valid name.")
            else:
                break

        while True:
            phone = input("Enter customer phone: ")
            if phone == "":
                print("Customer phone cannot be empty. Please enter a valid phone number.")
            else:
                break

        while True:   
            email = input("Enter customer email: ")
            if email == "":
                print("Customer email cannot be empty. Please enter a valid email address.")
            else:
                break
        while True:
            address = input("Enter customer address: ")
            if address == "":
                print("Customer address cannot be empty. Please enter a valid address.")
            else:
                break
            
        cursor.execute('''
                       INSERT INTO customers (Name, Phone, Email, Address)
                       VALUES (?, ?, ?, ?)''', (name, phone, email, address))
        
        conn.commit()

        print(f"Customer {name} added successfully!")
        conn.close()

def view_customers():
    conn = create_connection()

    if conn:
        cursor = conn.cursor()

        cursor.execute("SELECT * FROM customers")

        customers = cursor.fetchall()

        if not customers:
            print("No customers found.")

        else:
            print("\n===== CUSTOMER LIST =====")

            for customer in customers:
                print(f"""
Customer ID : {customer[0]}
Name        : {customer[1]}
Phone       : {customer[2]}
Email       : {customer[3]}
Address     : {customer[4]}
----------------------------
""")

        conn.close()
def create_rooms_table():
    conn = create_connection()

    if conn:
        cursor = conn.cursor()

        cursor.execute("""
        CREATE TABLE IF NOT EXISTS rooms (
            RoomID INTEGER PRIMARY KEY AUTOINCREMENT,
            RoomNumber TEXT NOT NULL UNIQUE,
            RoomType TEXT NOT NULL,
            Capacity INTEGER NOT NULL,
            Price REAL NOT NULL,
            Status TEXT NOT NULL
        )
        """)

        conn.commit()
        conn.close()

        print("Rooms table created successfully!")

def add_room():
    conn = create_connection()

    if conn:
        cursor = conn.cursor()

        while True:
            room_number = input("Enter room number: ").strip()

            if not room_number:
                print("Room number cannot be empty.")
            else:
                break

        while True:
            room_type = input(
                "Enter room type (Standard/Deluxe/Suite/Family): "
            ).strip()

            if not room_type:
                print("Room type cannot be empty.")
            else:
                break

        while True:
            try:
                capacity = int(input("Enter room capacity: "))

                if capacity <= 0:
                    print("Capacity must be greater than zero.")
                    continue

                break

            except ValueError:
                print("Please enter a valid number.")

        while True:
            try:
                price = float(input("Enter room price: "))

                if price <= 0:
                    print("Price must be greater than zero.")
                    continue

                break

            except ValueError:
                print("Please enter a valid price.")

        status = "Available"

        try:
            cursor.execute("""
            INSERT INTO rooms
            (RoomNumber, RoomType, Capacity, Price, Status)
            VALUES (?, ?, ?, ?, ?)
            """, (room_number, room_type, capacity, price, status))

            conn.commit()

            print(f"Room {room_number} added successfully!")

        except sqlite3.IntegrityError:
            print("Room number already exists.")

        conn.close()

def view_rooms():
    conn = create_connection()

    if conn:
        cursor = conn.cursor()

        cursor.execute("SELECT * FROM rooms")

        rooms = cursor.fetchall()

        if not rooms:
            print("No rooms found.")

        else:
            print("\n===== ROOM LIST =====")

            for room in rooms:
                print(f"""
Room ID     : {room[0]}
Room Number : {room[1]}
Room Type   : {room[2]}
Capacity    : {room[3]}
Price       : {room[4]}
Status      : {room[5]}
--------------------------------
""")

        conn.close()

def create_bookings_table():
    conn = create_connection()

    if conn:
        cursor = conn.cursor()

        cursor.execute("""
        CREATE TABLE IF NOT EXISTS bookings (
            BookingID INTEGER PRIMARY KEY AUTOINCREMENT,
            CustomerID INTEGER NOT NULL,
            RoomID INTEGER NOT NULL,
            CheckInDate TEXT NOT NULL,
            CheckOutDate TEXT NOT NULL,
            BookingStatus TEXT NOT NULL,

            FOREIGN KEY (CustomerID)
                REFERENCES customers(CustomerID),

            FOREIGN KEY (RoomID)
                REFERENCES rooms(RoomID)
        )
        """)

        conn.commit()
        conn.close()

        print("Bookings table created successfully!")
def add_booking():
    conn = create_connection()

    if conn:
        cursor = conn.cursor()

        try:
            print("\n===== CREATE BOOKING =====")

            customer_id = int(input("Enter Customer ID: "))
            room_id = int(input("Enter Room ID: "))

            check_in = input("Enter Check-In Date (YYYY-MM-DD): ")
            check_out = input("Enter Check-Out Date (YYYY-MM-DD): ")

            # Verify customer exists
            cursor.execute(
                "SELECT * FROM customers WHERE CustomerID = ?",
                (customer_id,)
            )

            customer = cursor.fetchone()

            if customer is None:
                print("Customer not found.")
                conn.close()
                return

            # Verify room exists
            cursor.execute(
                "SELECT Status FROM rooms WHERE RoomID = ?",
                (room_id,)
            )

            room = cursor.fetchone()

            if room is None:
                print("Room not found.")
                conn.close()
                return

            if room[0] != "Available":
                print("Room is not available.")
                conn.close()
                return

            # Create booking
            cursor.execute("""
            INSERT INTO bookings
            (
                CustomerID,
                RoomID,
                CheckInDate,
                CheckOutDate,
                BookingStatus
            )
            VALUES (?, ?, ?, ?, ?)
            """,
            (
                customer_id,
                room_id,
                check_in,
                check_out,
                "Reserved"
            ))

            # Update room status
            cursor.execute("""
            UPDATE rooms
            SET Status = ?
            WHERE RoomID = ?
            """,
            ("Reserved", room_id))

            conn.commit()

            print("Booking created successfully!")

        except ValueError:
            print("Please enter valid numeric IDs.")

        except Exception as e:
            print("Error:", e)

        finally:
            conn.close()

def view_bookings():
    conn = create_connection()

    if conn:
        cursor = conn.cursor()

        cursor.execute("""
            SELECT
            b.BookingID,
            c.Name,
            r.RoomNumber,
            b.CheckInDate,
            b.CheckOutDate,
            b.BookingStatus
            FROM bookings b
            JOIN customers c
            ON b.CustomerID = c.CustomerID
            JOIN rooms r
            ON b.RoomID = r.RoomID
        """)

        bookings = cursor.fetchall()

        if not bookings:
            print("No bookings found.")

        else:
            print("\n===== BOOKINGS =====")

        for booking in bookings:
            print(f"""
Booking ID  : {booking[0]}
Customer    : {booking[1]}
Room Number : {booking[2]}
Check-In    : {booking[3]}
Check-Out   : {booking[4]}
Status      : {booking[5]}
-----------------------------
""")

        conn.close()

if __name__ == "__main__":

    create_customers_table()
    create_rooms_table()
    create_bookings_table()

    while True:

        print("\n===== HOTEL BOOKING SYSTEM =====")
        print("1. Add Customer")
        print("2. View Customers")
        print("3. Add Room")
        print("4. View Rooms")
        print("5. Add Booking")
        print("6. View Bookings")
        print("7. Exit")

        choice = input("Choose an option: ")

        if choice == "1":
            add_customer()

        elif choice == "2":
            view_customers()

        elif choice == "3":
            add_room()

        elif choice == "4":
            view_rooms()

        elif choice == "5":
            add_booking()

        elif choice == "6":
            view_bookings()

        elif choice == "7":
            print("Goodbye!")
            break

        else:
            print("Invalid choice.")