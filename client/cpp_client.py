import requests

class CppClient:

    BASE_URL="http://localhost:9000"

    def add(self,a,b):

        r=requests.get(
            f"{self.BASE_URL}/add",
            params={"a":a,"b":b}
        )

        return r.json()["result"]