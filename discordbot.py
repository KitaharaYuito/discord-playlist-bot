#!python3.10
import os
import json
import colorama
import discord
from discord import app_commands
from apiclient.discovery import build

#定義
colorama.init()
white = colorama.Fore.WHITE
green = colorama.Fore.GREEN
red = colorama.Fore.RED
yellow = colorama.Fore.YELLOW
lInfo = white + '[' + colorama.Fore.LIGHTCYAN_EX + 'Info' + white + '] '
lError = white + '[' + red + 'Error' + white + '] '
lcom = white + '[' + yellow + 'Command' + white + '] '
join = white + '[' + colorama.Fore.LIGHTGREEN_EX + 'JOIN' + white + '] '
leave = white + '[' + colorama.Fore.LIGHTRED_EX + 'LEFT' + white + '] '

config_filePath = "config.json"
data_filePath = "data.json"

print(white + '[ここに名前]を起動しました\n')
print(white + '--------------------------------------------------')
#Discord設定
print('設定を読み込み中...', end = '')
try:
    with open(config_filePath, "r") as file:
        config = json.load(file)
        print(green + '完了')
except FileNotFoundError:
    print(red + '\nconfig.jsonが存在しません。設定を完了してください')
    print(white + '==================================================')
    TOKEN = input(white + 'トークンを入力してください\n>' + yellow)
    apiKey = input(white + 'apiキーを入力してください\n>' + yellow)
    print(white + '==================================================')
    print(green + '設定が完了しました。')

    config = {"TOKEN": TOKEN, "apiKey": apiKey}

    with open(config_filePath, "w") as file:
        json.dump(config, file)
else:
    TOKEN = config.get("TOKEN", "")
    apiKey = config.get("apiKey", "")
    if not TOKEN or not apiKey:
        print(red + '\nconfig.jsonの読み込みに失敗しました。再設定してください。')
        print(white + '==================================================')
        TOKEN = input('トークンを入力してください\n>' + yellow)
        apiKey = input(white + 'apiキーを入力してください\n>' + yellow)
        print(white + '==================================================')
        print(green + '再設定が完了しました。')

print(white + '--------------------------------------------------')
print('データを読み込み中...', end = '')

# ファイルが存在しない場合は空のJSONファイルを作成
if not os.path.exists(data_filePath):
    print(red + '失敗')
    print(red + '\ndata.jsonが存在しないため、新たに作成します。')
    with open(data_filePath, 'w') as file:
        json.dump({}, file)
# データの読み込み
with open(data_filePath, 'r') as file:
    data = json.load(file)
print(green + '完了')

print(white + '--------------------------------------------------')
print('Discordへ接続を開始します\n')


# 接続に必要なオブジェクトを生成
client = discord.Client(intents=discord.Intents.all())
tree = app_commands.CommandTree(client)

#起動時
@client.event
async def on_ready():
    print(white + '--------------------------------------------------')
    print('接続...' + green + '完了')
    print(white + '--------------------------------------------------\n')
    await tree.sync()

#メッセージ受信時
@client.event
async def on_message(message):
    if message.author.bot:
        return

    #if message.content == 'test':
        #await message.delete()

#コマンド
@tree.command(name="add", description="指定したURLの動画をマイリストに追加します。")
@app_commands.describe(url="YouTubeのURLを指定してください。")
async def AddURL(interaction: discord.Interaction, url:str):
    user = interaction.user

    videoID = url[-11:]
    youtube = build('youtube', 'v3', developerKey=apiKey)
    videos_response = youtube.videos().list(
        part='snippet,statistics',
        id='{},'.format(videoID)
    ).execute()
    snippetInfo = videos_response["items"][0]["snippet"]
    videoTitle = snippetInfo['title']
    videoThumbnail = 'https://i.ytimg.com/vi/' + videoID + '/maxresdefault.jpg'
    channelTitle = snippetInfo['channelTitle']

    userID = str(user.id)
    duplication = False
    if userID in data:
        if url not in data[userID]:
            data[userID].append(url)
        else:
            duplication = True
    else:
        data[userID] = [url]

    if duplication == False:
        with open(data_filePath, 'w') as file:
            json.dump(data, file, indent=2)

        embed=discord.Embed(title=videoTitle, description='楽曲を' + user.display_name +'さんのリストに追加しました。', url=url, color=0x00ff00)
        embed.set_author(name=channelTitle)
        embed.set_thumbnail(url=videoThumbnail)

        await interaction.response.send_message(embed = embed, ephemeral=True)
    else:
        await interaction.response.send_message(embed=discord.Embed(title='その楽曲は既に登録済みです。', color=0xff0000), ephemeral=True)

#Discordに接続
try:
    client.run(TOKEN)
except discord.LoginFailure:
    print(red + '\nログインに失敗しました。config.jsonを削除し再実行した後、正しいトークンを入力してください。')
except discord.HTTPException as e:
    print(red + f'\nDiscordAPIへの接続中にエラーが発生しました: {e}')
except discord.ClientException as e:
    print(red + f'\nクライアントが期待通りに動作しないエラーが発生しました: {e}')
except Exception as e:
    print(red + f'\n予期せぬエラーが発生しました: {e}')

input(white + '\nセッションを終了してください...')