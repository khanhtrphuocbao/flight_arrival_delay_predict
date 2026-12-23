import streamlit as st
import pandas as pd
import numpy as np

import matplotlib.pyplot as plt
import seaborn as sns
import plotly.figure_factory as ff

from delay_model import FEATURES, TARGET, evaluate, fit, predict_one, score, select_rows, time_split



#---------------------------- [ PAGE SETUP ] ----------------------------
# Setting the page title, layout, icon and initial sidebar state.

st.set_page_config(page_title="Reporting-Airline Ontime Performance", layout='wide',
                   page_icon=':airplane:', initial_sidebar_state='collapsed')

reduce_header_height_style = """
    <style>
        div.block-container {padding-top : 1rem;}
        ul.streamlit-expander {border-width: 2px !important; border-radius: .5rem;}
    </style>
"""
st.markdown(reduce_header_height_style, unsafe_allow_html=True)

sns.set(font_scale=.5)

@st.cache_data
def get_data(path):
    return pd.read_csv(path, parse_dates=['FlightDate'])


df = get_data('./data/cleaned/2022_full.csv')

df_ft = select_rows(df).drop(['Avg_Delay'], axis=1)

df_ft=df_ft[['DayOfWeek', 'FlightDate', 'Reporting_Airline', 'Dest', 
            'CRSDepTime', 'DepTime', 'DepDelay', 'CRSArrTime', 'ArrTime',
    'CRSElapsedTime', 'AirTime', 'Distance', 'ArrDelay']]


st.markdown('# Reporting-Airline Ontime Performance')
st.markdown("""## **Model** - predict delay time at arrival""")



    
train, test = time_split(df_ft)
y_test = test[TARGET]
model = fit(train)
y_pred = model.predict(test[FEATURES])

with st.expander("", True):
    col1, col2, col3 = st.columns(3)
    col1.markdown("### Prediction")

    with col2:
        depdelay = st.slider('Delay at departure',-50, 150)

    with col3:
        deptime = st.time_input('Departure time')

    res = predict_one(model, depdelay, deptime.hour, deptime.minute)

    st.metric('Predicted arrival delay', f'{res:.1f} mins')





st.markdown("### Feature selection")
# col1, col2 = st.columns([2,1])

st.write("**Numerical variables**")






with st.expander("Heatmap and Delay-time distribution", False):
    col1, col2, = st.columns(2)

    with col1:

        corr = df.drop(['Avg_Delay', 'Reporting_Airline', 'Dest',], axis=1)[['DayOfWeek',  
                'CRSDepTime', 'DepTime', 'DepDelay', 'CRSArrTime', 'ArrTime',
        'CRSElapsedTime', 'AirTime', 'Distance', 'ArrDelay']].corr()
        mask = np.triu(np.ones_like(corr))

        fig, ax = plt.subplots()
        sns.heatmap(corr, mask=mask, annot=True)
        st.write(fig)

    with col2:

        hist_data = df[['ArrDelay','DepDelay']].to_numpy().T
        group_labels = ['ArrDelay','DepDelay']

        figejemplo = ff.create_distplot(hist_data, group_labels,  show_hist=True, show_rug=False)

        st.plotly_chart(figejemplo, width='stretch')

    





with st.expander("after removing unexpected values (`DepDelay` > 150 mins)", False):
    col1, col2 = st.columns(2)
    with col1:
    

        fig, ax = plt.subplots()
        corr_ft = df_ft.drop(columns=['Reporting_Airline', 'Dest', 'FlightDate']).corr()
        sns.heatmap(corr_ft, mask=np.triu(np.ones_like(corr_ft)), annot=True)
        st.write(fig)
    with col2:
        hist_data = df_ft[['ArrDelay','DepDelay']].to_numpy().T
        group_labels = ['ArrDelay','DepDelay']

        figejemplo = ff.create_distplot(hist_data, group_labels,  show_hist=True, show_rug=False)

        st.plotly_chart(figejemplo, width='stretch')

df_ft['isWeekday'] = df_ft['DayOfWeek'] < 6

with st.expander("Categorical variable", False):
    col1, col2 = st.columns(2)
    with col1:

    # col1, col2 = st.columns(2)
    # with col1:
        st.write("ArrDelay in weekday and weekend")
        fig, ax = plt.subplots()
        sns.boxplot(data=df_ft, y='ArrDelay', x='isWeekday')
        st.write(fig)
    with col2:
        st.write("ArrDelay per airline")
        fig, ax = plt.subplots()
        sns.boxplot(data=df_ft, x='ArrDelay', y='Reporting_Airline', orient='h')
        st.write(fig)



st.markdown("### Modeling and Evaluation")
with st.expander("Multivariate Linear Regression", False):

    


    st.markdown("""Features: `DepDelay`, `DepTime`    Target variable: `ArrDelay`""")

    st.markdown("""Train set: flight from 01 - 14/01/2022

Test set: flight from 15 - 20/01/2022""")



    col1, col2 = st.columns(2)


    with col1:


        fig, ax = plt.subplots()
        sns.regplot(x=y_pred, y=y_test)
        ax.set(xlabel='fitted value', ylabel='actual value')
        st.write(fig)

    
    with col2:
        fig, ax = plt.subplots()
        sns.kdeplot(y_pred, color='r', label='fitted value')
        sns.kdeplot(y_test, color='b', label='actual value')
        plt.legend()
        st.write(fig)

with st.expander("", True):
    
    st.write('### Evaluation')

    col1, col2, col3, col4 = st.columns(4)

    metrics = score(y_test, y_pred)
    baseline = evaluate(df)['baseline']

    col1.metric("MAE (mins)", f"{metrics.mae:.2f}")
    col2.metric("RMSE (mins)", f"{metrics.rmse:.2f}")
    col3.metric("R2", f"{metrics.r2:.3f}")
    col4.metric("Baseline MAE (mins)", f"{baseline.mae:.2f}")
    st.caption("Baseline: departure delay plus the average offset seen in the train set. "
               "Flights arriving more than 150 minutes late are excluded.")
