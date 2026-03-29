import json
import os
import pymysql
from decimal import Decimal 


#@retry(stop =stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=2, max=30), reraise = True)
def getRankData(host, user, password, database, requested_rank):
    try:
        dbConn = pymysql.connect(
            host=host,
            user=user,
            password=password,
            database=database
        )
        dbCursor = dbConn.cursor()

        sql = """
                SELECT * from rank_breakdown where rank_name = %s
                """
        
        
        dbCursor.execute(sql, requested_rank)

        
        rows = dbCursor.fetchall()
        
        
        return rows
    except Exception as err:
        print(str(err))
        raise
    finally:
            try: 
                dbCursor.close()
            except: 
                pass
            try:
                dbConn.close()
            except:
                pass
    

def lambda_handler(event, context):

    try:
        if "pathParameters" not in event:
            raise Exception("request has no pathParameters")
        
        pathParameters = event["pathParameters"] 

        
        if "rank" not in pathParameters:
            raise Exception("request has no key 'rank'")

        requested_rank = pathParameters["rank"]

        

        # Read credentials from environment
        host = os.environ.get("DB_HOST")
        user = os.environ.get("DB_USER")
        password = os.environ.get("DB_PASS")
        database = os.environ.get("DB_NAME")


        result = getRankData(host,  user, password, database,requested_rank )

        if(len(result) == 0):
            raise Exception("no such rank")

        converted = []
        for row in result:
            converted.append([float(x) if isinstance(x, Decimal) else x for x in row])

        print(converted)

        rank_name = converted[0][1]
        rank_order = converted[0][2]
        tr = converted[0][3]
        players = converted[0][4]
        position_rank = converted[0][5]
        top_percent = converted[0][6]
        apm = converted[0][7]
        pps = converted[0][8]
        vs = converted[0][9]


        data = {
            "message": "success",
            "rank_name": rank_name,
            "rank_order": rank_order,
            "tr": tr,
            "players": players,
            "position_rank": position_rank,
            "top_percent": top_percent,
            "apm": apm,
            "pps": pps,
            "vs": vs
        }

        print(data)
        
        return {
            'statusCode': 200,
            'body': json.dumps(data)
        }
    except Exception as e:  
        print("**Exception")
        print("**Message:", str(e))


        body = {
        "message": str(e),
        "rank": None
        }


        if str(e).startswith("request has no"):
        #
        # client error as we were not called correctly:
        #
            return {
                'statusCode': 400,
                'body': json.dumps(body)
            }
        elif str(e).startswith("no such"):
            return{
                'statusCode': 400,
                'body': json.dumps(body)
            }
        else:
        #
        # server-side error:
        #
            return {
                'statusCode': 500,
                'body': json.dumps(body)
            }
