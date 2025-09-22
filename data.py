import numpy as np
import pandas as pd

data = pd.read_csv('c:/users/firat/Desktop/imdb/users.data',sep="\t",names=["user_id","item_id","rating","timestamp"])
data.head()

filmler = pd.read_csv('c:/users/firat/Desktop/imdb/movie_id_titles.csv')
filmler.head()
data=pd.merge(data,filmler,on="item_id") #tabloları birleştirme

tablo=data.pivot_table(index="user_id",columns="title",values="rating")
print(tablo.head())

