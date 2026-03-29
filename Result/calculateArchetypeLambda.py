import json

def lambda_handler(event, context):

    try:

        if "pathParameters" not in event:
            raise Exception("request has no pathParameters")

        pathParameters = event["pathParameters"]
    
        userRelativeStats = {
            "relativeAPM": float(pathParameters["relativeAPM"]),
            "relativePPS": float(pathParameters["relativePPS"]),
            "relativeVS": float(pathParameters["relativeVS"]),
            "relativeGarbageSent": float(pathParameters["relativeGarbageSent"]),
            "relativeGarbageReceived": float(pathParameters["relativeGarbageReceived"]),
            "relativeWins": float(pathParameters["relativeWins"])
        }

        archetypes = {
            "Average": Archetype(
                1.0,
                1.0,
                1.0,
                1.0,
                1.0,
                1.0,
            ),
            "Opener Main": Archetype(
                1.2,
                1.2,
                1.0,
                1.0,
                0.8,
                1.0,
            ),
            "Sprinter": Archetype(
                0.8,
                1.2,
                1.0,
                1.0,
                1.0,
                1.0,
            ),
            "Efficiency Master": Archetype(
                1.2,
                0.8,
                1.0,
                1.0,
                1.0,
                1.0,
            ),
            "Tank": Archetype(
                1.0,
                1.0,
                1.2,
                1.0,
                1.2,
                1.0,
            ),
            "Magician": Archetype(
                1.0,
                1.0,
                1.0,
                0.8,
                1.2,
                1.0,
            ),
            "Counter Spiker": Archetype(
                1.0,
                1.2,
                1.0,
                0.8,
                1.0,
                1.0,
            )
        }

        most_similar_name = ""
        most_similar_similarity = 0.0

        for archetype_name, archetype in archetypes.items():
            similarity = archetype.check_similarity(userRelativeStats)
            if similarity > most_similar_similarity:
                most_similar_similarity = similarity
                most_similar_name = archetype_name

        return {
            'statusCode': 200,
            'body': json.dumps({
                'message': "success",
                'archetype': most_similar_name,
                'similarity': most_similar_similarity
            })
        }
    
    except Exception as err:

        print("ERROR: " + str(err))

        return {
            'statusCode': 500,
            'body': json.dumps({
                'message': str(err),
                'archetype': "",
                'similarity': 0.0
            })
        }


class Archetype:

    """
    SIMILARITY_SCALE
    A similarity scalar of N means that if a user's relative
    statistic and an archetype's set relative statistic are off by
    N, then the user is 50% similar to that archetype.
    """
    SIMILARITY_SCALE = {
        "relativeAPM": 1.0,
        "relativePPS": 1.0,
        "relativeVS": 1.0,
        "relativeGarbageSent": 1.0,
        "relativeGarbageReceived": 1.0,
        "relativeWins": 1.0
    }

    def __init__(
        self,
        relativeAPM,
        relativePPS,
        relativeVS,
        relativeGarbageSent,
        relativeGarbageReceived,
        relativeWins
    ):
        self.relativeStats = {
            "relativeAPM": relativeAPM,
            "relativePPS": relativePPS,
            "relativeVS": relativeVS,
            "relativeGarbageSent": relativeGarbageSent,
            "relativeGarbageReceived": relativeGarbageReceived,
            "relativeWins": relativeWins
        }
    
    def check_similarity(
        self,
        userRelativeStats : dict
    ):
        """
        Given the values of some user's statistics, calculates a value
        for how similar the user is to this Archetype, based on an
        exponential decay scale.
        For a given statistic, if the user's and archetype's values are
        the same, then the similarity value for that statistic is 1.0.
        If they differ by the SIMILARITY_SCALE value for that statistic,
        the similarity value for that statistic is 0.5. If they differ
        by twice the SIMILARITY_SCALE value, the similarity is 25%, etc.
        """

        similarity = 1.0

        for key, user_stat in userRelativeStats.items():

            my_stat = self.relativeStats[key]

            diff = user_stat - my_stat

            # A user value below LOW target stats stays at 100%
            # A user value above HIGH target stats stays at 100%
            if my_stat < 1.0 and diff < 0.0:
                stat_similarity = 1.0
            elif my_stat > 1.0 and diff > 0.0:
                stat_similarity = 1.0
            else:
                abs_diff = abs(diff)

                stat_similarity = \
                0.5 ** (abs_diff / Archetype.SIMILARITY_SCALE[key])

            similarity = similarity * stat_similarity

        return similarity