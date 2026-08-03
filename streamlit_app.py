import streamlit as st      
import requests     

st.title("AI Content Generator")

user_request = st.text_area("User Request")

email = st.text_input("Email")

password = st.text_input(
    "Password",
    type="password"
)

niche = st.text_input("Niche")

brand_name = st.text_input("Brand Name")

target_audience = st.text_input("Target Audience")

brand_voice = st.text_input("Brand Voice")

key_topics = st.text_input("Key Topics")

country_name = st.text_input("Country")

if st.button("Generate"):

    data = {
        "user_request": user_request,
        "email": email,
        "password": password,
        "niche": niche,
        "brand_name": brand_name,
        "target_audience": target_audience,
        "brand_voice": brand_voice,
        "key_topics": key_topics,
        "country_name": country_name
    }

    st.write(data)

    response = requests.post(
        "http://127.0.0.1:8000/generate",
        json=data
    )

    st.write(response.json())   