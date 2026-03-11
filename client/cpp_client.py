import requests

class CppClient:

    BASE_URL="http://localhost:9001"

    def multiply(self,a,b):

        r=requests.get(
            f"{self.BASE_URL}/multiply",
            params={"a":a,"b":b}
        )

        return r.json()["result"]