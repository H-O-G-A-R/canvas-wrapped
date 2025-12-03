import streamlit as st
from st_files_connection import FilesConnection
import os 

import pandas as pd

conn = st.connection('gcs', type=FilesConnection)

# Load your CSV data
activity = conn.read("dsteam_data_store/source=wrapped/activity172.csv", input_format="csv", ttl=600)
chats = conn.read("dsteam_data_store/source=wrapped/chats172.csv", input_format="csv", ttl=600)
submissions = conn.read("dsteam_data_store/source=wrapped/submissions172.csv", input_format="csv", ttl=600)
views = conn.read("dsteam_data_store/source=wrapped/views172.csv", input_format="csv", ttl=600)

all_page = conn.read("dsteam_data_store/source=wrapped/all_views172.csv", input_format="csv", ttl=600)
all_page_views = conn.read("dsteam_data_store/source=wrapped/all_page_views172.csv", input_format="csv", ttl=600)

clusters = conn.read("dsteam_data_store/source=wrapped/clusters172.csv", input_format="csv", ttl=600)
desc_row = conn.read("dsteam_data_store/source=wrapped/descriptions.csv", input_format="csv", ttl=600)

# Streamlit Page Config
st.set_page_config(page_title="Canvas Wrapped", layout="wide")

hash_id = st.text_input("Enter Your Password:", placeholder="")

# if entered student id
if hash_id:
    # get metrics for each wrapped metric
    act_row = activity[activity.hash == hash_id]
    chat_row = chats[chats.hash == hash_id]
    submissions_row = submissions[(submissions.hash == hash_id) & (submissions.type == "[TQZ]")]
    view = views[views.hash == hash_id]
    cluster_row = clusters[clusters.hash == hash_id]

    # get chattiest day
    if not chat_row.empty:
        chattiest_day = chat_row.loc[chat_row["message"].idxmax()]

    # get most_viewed page
    most_viewed_row = view.loc[view['Times Viewed'].idxmax()]
    least_viewed_row = view.loc[view['Times Viewed'].idxmin()]

    st.title(f"{act_row.name.values[0]} - 📚 Canvas Wrapped Phase 1 (Cohort A)")

    # start with first row of columns describing students outcomes
    st.header(" Your Course Highlights")
    col1, col2, col3 = st.columns(3, border=True)

    with col1:
        # students time on canvas
        st.subheader("Your Time on Canvas ⏰")
        activity_time = act_row.total_activity_time.values[0]
        days = round(activity_time / (60 * 24), 2)
        st.write(f"You were on Canvas for **{activity_time} minutes**. That's **{days} days**! This puts you at the **{act_row.activity_rank.values[0]} percentile** of your classmates.")
        st.write(f"Your most viewed web-page was...")
        st.write(f"**{most_viewed_row["Content Name"]}** with **{most_viewed_row["Times Viewed"]}** view(s)")

    with col2:
        st.subheader("Your Quizzes 📝")
        st.write(f"On average you submitted your quizzes **{submissions_row.early_submission.values[0]} hours early**! This puts you at the **{submissions_row.submission_rank.values[0]} percentile** of your classmates.")

    with col3:
        st.subheader("Your Zoom Chats 💬")
        if not chat_row.empty:
            tot_chats = chat_row.message.sum()
            avg_chats = round(tot_chats / (len(chat_row.date.unique())))
            st.write(f"Your chattiest day on Zoom was on **{chattiest_day.date}** with a total of **{chattiest_day.message} messages**!")
            st.write(f"You sent **{tot_chats} messages** in total. That's about **{avg_chats} messages** for each class! Keep it up!")
        else:
            st.write(f"You haven't sent a Zoom message just yet 😞. But if you're someone that prefers to use the mic, go you!")

    # next row describing spirit animal
    st.header("Your (Machine-Learning Determined) Canvas Spirit Animal is...")
    image_col, animal_col = st.columns([1, 2], border=True)

    animal = cluster_row.spirit_animal.values[0]
    blurb = desc_row[desc_row.spirit_animal == animal].blurb.values[0]
    description = desc_row[desc_row.spirit_animal == animal].description.values[0]
    with image_col:
        st.image(f"utils/images/{animal}.jpg")
    with animal_col:
        st.header(f"...The {animal}")
        st.subheader(f"{blurb}")
        st.write(description.replace("\\n", "\n"), unsafe_allow_html=True)

    # make another row describing effort as a cohort
    st.header("As a cohort, you all...")
    col4, col5, col6 = st.columns(3, border=True)
    with col4:
        tot_time = activity.total_activity_time.sum()
        tot_days = round(tot_time / (60 * 24), 2)
        # students time on canvas
        st.write(f"...collectively spent **{tot_time} minutes** on Canvas! That's **{tot_days} days** 😲.")
        st.write("That's also about the same time that it takes for a red cabbage to [fully grow](https://www.growveg.com/plants/us-and-canada/how-to-grow-summer-red-cabbages/).")
        st.image("utils/images/redcabbage.jpg")

    with col5:
        tot_chats = chats.message.sum()
        avg_chats = round(tot_chats / (len(chats.date.unique())))
        st.write(f"...collectively sent **{tot_chats} messages** over Zoom.")
        st.write(f"That's about **{avg_chats} messages** per class!")

    with col6:
        top_page = all_page.iloc[0] 
        top_content = top_page["Content Name"]
        top_views = top_page["Times Viewed"]

        st.write(f"...collectively looked at the {top_content} section **{top_views} times**!")
        st.write("Your all-time 'favorite' pages were...")
        all_page_views

    st.write("**Thank you for being part of this fellowship! We look forward to supporting you in your Data Science career goals for Phase 2!**")
