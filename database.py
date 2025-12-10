#!/usr/bin/env python3
import psycopg2

#####################################################
##  Database Connection
#####################################################

'''
Connect to the database using the connection string
'''

def openConnection():
    # connection parameters - ENTER YOUR LOGIN AND PASSWORD HERE
    userid = "y24s2c9120_zwei0262"
    passwd = "Wzy19980303"
    myHost = "awsprddbs4836.shared.sydney.edu.au"

    # Create a connection to the database
    conn = None
    try:
        # Parses the config file and connects using the connect string
        conn = psycopg2.connect(database=userid,
                                user=userid,
                                password=passwd,
                                host=myHost)
        # print("Database connection established.")

    except psycopg2.Error as sqle:
        print("psycopg2.Error : " + sqle.pgerror)

    # return the connection to use
    return conn


'''
Validate staff based on username and password
'''
def checkLogin(login, password):
    userinfo = None

    try:
        conn = openConnection()
        curs = conn.cursor()
        curs.execute("SET search_path TO test")

        curs.execute("SELECT UserName, Password, FirstName, LastName, Email FROM Administrator\
                WHERE LOWER(UserName) = LOWER(%s) AND Password = %s", (login, password), )
        user = curs.fetchone()

        if user is None:
            print("Wrong login userName or password")
        else:
            userinfo = [user[0], user[2], user[3], user[4]]
            # print(userinfo)

    except psycopg2.Error as sqle:
        print("There is a problem with check User login. " + sqle.pgerror)

    finally:
        # commit the transaction
        conn.commit()

        # clean up #/
        curs.close()
        conn.close()

    return userinfo



'''
List all the associated admissions records in the database by staff
'''

def findAdmissionsByAdmin(login):
    admission_list = []

    try:
        
        conn = openConnection()
        curs = conn.cursor()
        curs.execute("SET search_path TO test")

        
        curs.execute("""SELECT a.AdmissionID, at.AdmissionTypeName, d.DeptName, a.DischargeDate, a.Fee, 
                                   CONCAT(p.FirstName, ' ', p.LastName) as PatientName, a.Condition
                            FROM Admission a
                            JOIN AdmissionType at ON a.AdmissionType = at.AdmissionTypeID
                            JOIN Department d ON a.Department = d.DeptID
                            JOIN Patient p ON a.Patient = p.PatientID
                            JOIN Administrator ad ON a.Administrator = ad.UserName
                            WHERE ad.UserName = %s
                              AND (a.DischargeDate IS NULL OR a.DischargeDate >= CURRENT_DATE - INTERVAL '2 years')
                            ORDER BY a.DischargeDate IS NULL DESC, a.DischargeDate ASC, p.LastName ASC""",
                     (login,))

        
        admissions = curs.fetchall()

        
        admission_list = [{
            'admission_id': row[0],
            'admission_type': row[1],
            'admission_department': row[2],
            'discharge_date': row[3],
            'fee': row[4],
            'patient': row[5],
            'condition': row[6]
        } for row in admissions]

    except psycopg2.Error as sqle:
        print("There is a problem with find admissions by admin. " + sqle.pgerror)

    finally:
       
        conn.commit()

        
        curs.close()
        conn.close()

    return admission_list


'''
Find a list of admissions based on the searchString provided as parameter
See assignment description for search specification
'''


def findAdmissionsByCriteria(searchString):
    search_list = []

    conn = openConnection()
    curs = conn.cursor()
    curs.execute("SET search_path TO test")

    try:
        curs.callproc('findAdmissionsByCriteria', [searchString])
        results = curs.fetchall()

        
        search_list = [{
            'admission_id': row[0],
            'admission_type': row[1],
            'admission_department': row[2],
            'discharge_date': row[3],
            'fee': row[4],
            'patient': row[5],
            'condition': row[6]
        } for row in results]

    except psycopg2.Error as sqle:
        print("Error calling stored procedure:" + sqle.pgerror)

    finally:
        conn.commit()

        curs.close()
        conn.close()

    return search_list


'''
Add a new admission
'''



def addAdmission(type_name, department, patient, condition, admin):
    try:
        conn = openConnection()
        curs = conn.cursor()
        curs.execute("SET search_path TO test")

        curs.execute('SELECT addAdmission(%s, %s, %s, %s, %s)', (type_name, department, patient, condition, admin))

    except psycopg2.Error as sqle:
        
        print("添加入院记录时出错：" + str(sqle))
        return False

    finally:
        if conn:
            conn.commit()

            if curs:
                curs.close()
            conn.close()

    return True




'''
Update an existing admission
'''

def updateAdmission(id, type_name, department_name, dischargeDate, fee, patient, condition):
    try:
        conn = openConnection()  
        curs = conn.cursor()
        curs.execute("SET search_path TO test")

        curs.callproc('updateAdmission', [id, type_name, department_name, patient, fee, dischargeDate, condition])

    except ValueError as ve:
        print("Error:", ve)
        return False

    except psycopg2.Error as sqle:
        print("There was a problem updating the admission. " + str(sqle))
        return False

    finally:
        if conn:
            conn.commit()
        if curs:
            curs.close()
        if conn:
            conn.close()

    return True
