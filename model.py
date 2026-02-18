import pandas as pd
from sklearn.metrics.pairwise import cosine_similarity
from sklearn.feature_extraction.text import CountVectorizer

df = pd.read_csv("data/restaurants.csv")

df['tags'] = df['Cuisine'] + " " + df['Location']

cv = CountVectorizer()
vectors = cv.fit_transform(df['tags']).toarray()

similarity = cosine_similarity(vectors)

def recommend(restaurant):
    index = df[df['Restaurant_Name'] == restaurant].index[0]
    distances = sorted(list(enumerate(similarity[index])), reverse=True, key=lambda x:x[1])

    for i in distances[1:6]:
        print(df.iloc[i[0]].Restaurant_Name)

recommend("Dominos")
