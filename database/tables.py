from database.connection import DatabaseConnection

def createTables():
    """Creation of Tables"""
    try:
        db_config = DatabaseConnection()
        cursor = db_config.cursor()
        users_table_query = """
        CREATE TABLE IF NOT EXISTS USERS(
            USERID BIGINT AUTO_INCREMENT PRIMARY KEY,
            USERNAME VARCHAR(50) NOT NULL,
            EMAIL VARCHAR(50) NOT NULL UNIQUE,
            HASHPASSWORD VARCHAR(255) NOT NULL,
            ROLE ENUM('ADMIN','USER') DEFAULT 'ADMIN',
            GENDER ENUM('MALE','FEMALE'),
            PHONE VARCHAR(20),
            DATEOFBIRTH DATE,
            PROFILENAME VARCHAR(255),
            PROFILEPATH VARCHAR(255),
            IS_ACTIVE BOOLEAN DEFAULT TRUE,
            IS_VERIFIED BOOLEAN NOT NULL DEFAULT FALSE,
            OTP_HASH CHAR(64),
            OTP_EXPIRES_AT DATETIME,
            OTP_ATTEMPTS TINYINT UNSIGNED NOT NULL DEFAULT 0,
            CREATED_AT TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            UPDATED_AT TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
        );"""
        
        products_table_query = """
        CREATE TABLE IF NOT EXISTS PRODUCTS(
            PRODUCTID BIGINT AUTO_INCREMENT PRIMARY KEY,
            PRODUCTNAME VARCHAR(100) NOT NULL,
            DESCRIPTION TEXT,
            CATEGORY VARCHAR(50),
            QUANTITY INT UNSIGNED DEFAULT 0,
            BUYPRICE FLOAT(15, 2) DEFAULT 0.0,
            SALEPRICE FLOAT(15, 2) DEFAULT 0.0,
            IMGNAME VARCHAR(100),
            STOREDPATH VARCHAR(255),
            IS_ACTIVE BOOLEAN DEFAULT TRUE,
            CREATED_AT TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            UPDATED_AT TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
        );"""
        
        orders_table_query = """
        CREATE TABLE IF NOT EXISTS ORDERS(
            ORDERID BIGINT AUTO_INCREMENT PRIMARY KEY,
            USERID BIGINT,
            STATUS ENUM('PENDING','PAID','SHIPPED','DELIVERED','CANCELLED') DEFAULT 'PENDING',
            ADDRESS VARCHAR(255),
            CHECKOUT_KEY CHAR(64) UNIQUE,
            CREATED_AT TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (USERID) REFERENCES USERS(USERID)
        );"""
        
        orderdetails_table_query = """
        CREATE TABLE IF NOT EXISTS ORDER_DETAILS(
            ORDERID BIGINT,
            PRODUCTID BIGINT,
            QUANTITY INT UNSIGNED DEFAULT 1,
            PRICE FLOAT(15, 2) DEFAULT 0.0,
            SUBTOTAL FLOAT(15, 2) GENERATED ALWAYS AS (QUANTITY * PRICE) STORED,
            FOREIGN KEY (ORDERID) REFERENCES ORDERS(ORDERID),
            FOREIGN KEY (PRODUCTID) REFERENCES PRODUCTS(PRODUCTID)
        );"""
        
        payments_table_query = """
        CREATE TABLE IF NOT EXISTS PAYMENTS(
            PAYMENTID BIGINT AUTO_INCREMENT PRIMARY KEY,
            USERID BIGINT,
            ORDERID BIGINT,
            METHOD ENUM('CASH','CARD','UPI','NETBANKING'),
            AMOUNT FLOAT(20, 2) DEFAULT 0.0,
            CREATED_AT TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (USERID) REFERENCES USERS(USERID),
            FOREIGN KEY (ORDERID) REFERENCES ORDERS(ORDERID)
        );"""
        
        cart_table_query = """
        CREATE TABLE IF NOT EXISTS CART(
            CARTID BIGINT AUTO_INCREMENT PRIMARY KEY,
            USERID BIGINT,
            PRODUCTID BIGINT,
            QUANTITY INT DEFAULT 1,
            FOREIGN KEY (USERID) REFERENCES USERS(USERID),
            FOREIGN KEY (PRODUCTID) REFERENCES PRODUCTS(PRODUCTID)
        );"""
        
        tables = [
            users_table_query, 
            products_table_query, 
            orders_table_query, 
            orderdetails_table_query, 
            payments_table_query, 
            cart_table_query
        ]
        
        for table_query in tables:
            cursor.execute(table_query)

        cursor.execute("SHOW COLUMNS FROM USERS")
        existing_columns = {row[0].lower() for row in cursor.fetchall()}
        migrations = {
            "is_verified": "ALTER TABLE USERS ADD COLUMN IS_VERIFIED BOOLEAN NOT NULL DEFAULT FALSE",
            "otp_hash": "ALTER TABLE USERS ADD COLUMN OTP_HASH CHAR(64)",
            "otp_expires_at": "ALTER TABLE USERS ADD COLUMN OTP_EXPIRES_AT DATETIME",
            "otp_attempts": "ALTER TABLE USERS ADD COLUMN OTP_ATTEMPTS TINYINT UNSIGNED NOT NULL DEFAULT 0",
        }
        for column_name, migration in migrations.items():
            if column_name not in existing_columns:
                cursor.execute(migration)

        cursor.execute("SHOW COLUMNS FROM ORDERS")
        order_columns = {row[0].lower() for row in cursor.fetchall()}
        if "checkout_key" not in order_columns:
            cursor.execute(
                "ALTER TABLE ORDERS ADD COLUMN CHECKOUT_KEY CHAR(64) UNIQUE"
            )
        cursor.execute(
            """ALTER TABLE ORDERS MODIFY STATUS
            ENUM('PENDING','PAID','SHIPPED','DELIVERED','CANCELLED')
            DEFAULT 'PENDING'"""
        )
        migrations = {
            "razorpay_order_id": "ALTER TABLE ORDERS ADD COLUMN RAZORPAY_ORDER_ID VARCHAR(100)",
            "razorpay_payment_id": "ALTER TABLE ORDERS ADD COLUMN RAZORPAY_PAYMENT_ID VARCHAR(100)",
            "payment_amount_paise": "ALTER TABLE ORDERS ADD COLUMN PAYMENT_AMOUNT_PAISE INT UNSIGNED",
        }
        for column_name, migration in migrations.items():
            if column_name not in order_columns:
                cursor.execute(migration)

        db_config.commit()
        return "Tables created successfully."
        
    except Exception as e:
        return f"Something went wrong in Database/tables.py: {e}"