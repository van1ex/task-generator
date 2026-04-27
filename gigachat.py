import pypandoc
import requests
import json
task = 'При прямолинейном движении зависимость координаты тела х от времени t имеет вид: х = 5 + 2t + 4t2. скорость тела в момент времени t = 2 с при таком движении?'


url = "https://ngw.devices.sberbank.ru:9443/api/v2/oauth"
payload={
'scope': 'GIGACHAT_API_PERS'
}
headers = {
'Content-Type': 'application/x-www-form-urlencoded',
'Accept': 'application/json',
'RqUID': '70b9bc98-c2a4-4684-af60-a7c58512b3be',
'Authorization': 'Basic MTBhMzY5YmItMDY2MC00NGU2LTg0NzAtNWY3M2U4MWQ3OGI2OjA0ZWYwOTIxLTliOWItNGM4ZC1iNDZjLWI5ZGJiYzQyOTRmYg=='
}
token = requests.request("POST", url, headers=headers, data=payload, verify=False)
access_token = token.json()['access_token']

url = "https://gigachat.devices.sberbank.ru/api/v1/chat/completions"
payload = json.dumps({
"model": "GigaChat",
"messages": [
    {
    "role": "user",
    # "content": f"Прошу вас пересмотреть эту задачу {task}. Необходимо внести следующие изменения: измени цифры и условие в этой задаче так чтобы уравнение было другое. необходимо вывести только изменённую задачу, не решать её и ничего больше"
        "content": f"измени эту задачу {task}"
    }
],
"stream": False,
"repetition_penalty": 1
})
headers = {
'Content-Type': 'application/json',
'Accept': 'application/json',
'Authorization': f'Bearer {access_token}'
}
response = requests.request("POST", url, headers=headers, data=payload, verify=False)
contente = response.json()['choices'][0]['message']['content']

text_output1 = pypandoc.convert_text(contente, 'plain', format='latex')

text_output = pypandoc.convert_text(text_output1, 'plain', format='latex')
print(text_output)
