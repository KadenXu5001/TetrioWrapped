import json
import requests
import boto3
import base64

def lambda_handler(event, context):
    # TODO implement
  try:
    
    if "pathParameters" not in event:
      raise Exception("request has no pathParameters")
      
    pathParameters = event["pathParameters"] 

    
    if "username" not in pathParameters:
      raise Exception("request has no key 'username'")

    username = pathParameters["username"]
    
    print("username:", username)

    ## https://ch.tetr.io/api/users/caboozled_pie/records/league/recent


    Url = f"https://ch.tetr.io/api/users/{username}/records/league/recent"


    headers = {
        'User-Agent': 'MyTetrStatsScript/1.0 '
    }

    # Pass it into the get request
    response = requests.get(Url, headers=headers)
    data = response.json()

    # Check for errors
    if data["success"] == False:
      if data["error"]["msg"].startswith("No such user"):
        raise Exception("no such username")
      else:
        raise Exception(data["error"]["msg"])

    rankURL = f"https://ch.tetr.io/api/users/{username}/summaries/league"
    rankRespose = requests.get(rankURL, headers=headers)
    rank = rankRespose.json()
    rank = rank["data"]["rank"]

    if(rank == None):
      raise Exception("no such username")

    entries = data["data"]["entries"]

    totalAPM = 0
    totalPPS = 0
    totalVS = 0
    totalGarbageSent = 0
    totalGarbageReceived = 0
    wins = 0 

    games = 0


    for entry in entries:
      leaderboard = entry["results"]["leaderboard"]
      
      
      winner = leaderboard[0]
      winnerName = winner["username"]

      
      
      if(winnerName == username):
        user = leaderboard[0]
      else:
        user = leaderboard[1]

      totalAPM += user["stats"]["apm"]
      totalPPS += user["stats"]["pps"]
      totalVS += user["stats"]["vsscore"]
      totalGarbageSent += user["stats"]["garbagesent"]
      totalGarbageReceived += user["stats"]["garbagereceived"]
      wins += user["wins"]

      games += len(entry["results"]["rounds"])

      

    

    data = {
      "message": "success",
      "username": username,
      "totalAPM": totalAPM,
      "totalPPS": totalPPS,
      "totalVS": totalVS,
      "totalGarbageSent": totalGarbageSent,
      "totalGarbageReceived": totalGarbageReceived,
      "wins": wins,
      "games": games,
      "rank": rank
    }

    print(data)

    return {
        'statusCode': 200,
        'body': json.dumps(data)
    }

  #
  # exception handling:
  #
  except Exception as e:
    print("**Exception")
    print("**Message:", str(e))


    body = {
      "message": str(e),
      "username": None,
      "totalAPM": None,
      "totalPPS": None,
      "totalVS": None,
      "totalGarbageSent": None,
      "totalGarbageReceived": None,
      "wins": None,
      "games": None,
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

    
