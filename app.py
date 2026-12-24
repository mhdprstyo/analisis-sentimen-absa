from flask import Flask, render_template, jsonify
import pandas as pd
import os
import matplotlib
matplotlib.use('Agg')  # Wajib untuk backend non-interaktif
import matplotlib.pyplot as plt
from wordcloud import WordCloud
import io
import base64
import re
from collections import Counter

app = Flask(__name__)

# ==========================================
# LOAD DATASET BARU (dataset_absa_final.csv)
# ==========================================
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATABASE_PATH = os.path.join(BASE_DIR, 'data', 'dataset_absa_final.csv')

df_raw = pd.read_csv(DATASET_PATH)
df_raw['sentimen'] = df_raw['sentimen'].str.strip().str.capitalize()
df_raw['aspek']    = df_raw['aspek'].str.strip()
df_raw['aplikasi'] = df_raw['aplikasi'].str.strip()

APPS   = ['Kredivo', 'Akulaku', 'Easycash']
ASPEKS = ['Bunga', 'Penagihan', 'Privasi Data']

# ==========================================
# WARNA KONSISTEN UNTUK SEMUA HALAMAN
# ==========================================
COLORS = {
    'Kredivo':      '#4361ee',
    'Akulaku':      '#f72585',
    'Easycash':     '#7209b7',
    'Bunga':        '#f8961e',
    'Penagihan':    '#43aa8b',
    'Privasi Data': '#277da1',
    'Positif':      '#06d6a0',
    'Netral':       '#ffd166',  # Warna kuning/gold untuk Netral
    'Negatif':      '#ef233c',
}

APP_COLORS_LIST = [COLORS[ap] for ap in APPS]
ASPECT_COLORS_LIST = [COLORS[asp] for asp in ASPEKS]


def generate_kesimpulan(df):
    lines = []
    total   = len(df)
    neg_pct = round((df['sentimen']=='Negatif').sum() / total * 100, 1)
    net_pct = round((df['sentimen']=='Netral').sum() / total * 100, 1)
    pos_pct = round((df['sentimen']=='Positif').sum() / total * 100, 1)
    
    lines.append(f"Dari total <strong>{total:,} ulasan</strong> yang dianalisis, dominasi sentimen terbagi menjadi <strong>{pos_pct}% Positif</strong>, <strong>{net_pct}% Netral</strong>, dan <strong>{neg_pct}% Negatif</strong>.")

    neg_ratio = df.groupby('aplikasi')['sentimen'].apply(lambda x: (x=='Negatif').mean())
    worst     = neg_ratio.idxmax()
    worst_pct = round(neg_ratio[worst] * 100, 1)
    lines.append(f"Aplikasi <strong>{worst}</strong> memiliki persentase sentimen negatif tertinggi sebesar <strong>{worst_pct}%</strong>.")

    asp_ratio = df.groupby('aspek')['sentimen'].apply(lambda x: (x=='Negatif').mean())
    worst_asp     = asp_ratio.idxmax()
    worst_asp_pct = round(asp_ratio[worst_asp] * 100, 1)
    lines.append(f"Aspek <strong>{worst_asp}</strong> menjadi keluhan terbanyak dengan <strong>{worst_asp_pct}%</strong> ulasan negatif.")

    dom_asp = df['aspek'].value_counts().idxmax()
    dom_n   = int(df['aspek'].value_counts().max())
    lines.append(f"Aspek yang paling banyak dibahas adalah <strong>{dom_asp}</strong> dengan <strong>{dom_n:,} ulasan</strong>.")

    lines.append("Secara keseluruhan, meskipun terdapat ulasan bersentimen positif dan netral, masyarakat masih memiliki perhatian khusus terhadap praktik penagihan dan kebijakan bunga.")
    return lines


# ==========================================
# WORD CLOUD GENERATOR
# ==========================================

def generate_wordcloud_data(df, sentiment=None, max_words=120):
    """
    Generate word cloud dari data
    sentiment: 'Positif', 'Netral', 'Negatif', atau None (semua data)
    """
    if sentiment:
        text_data = df[df['sentimen'] == sentiment]['text'] 
    else:
        text_data = df['text'] 
    
    if len(text_data) == 0:
        return {'image': None, 'top_words': [], 'total_words': 0}
    
    all_text = ' '.join(text_data.astype(str).tolist())
    
    extra_stopwords = [
        'pinjaman', 'aplikasi', 'saya', 'ini', 'itu', 'yang', 'dan', 'di', 'ke', 'dari',
        'pada', 'untuk', 'dengan', 'oleh', 'sebagai', 'dalam', 'juga', 'sudah', 'belum',
        'akan', 'bisa', 'dapat', 'saja', 'lagi', 'masih', 'tidak', 'bukan', 'karena',
        'kalau', 'kalo', 'karna', 'krna', 'ajah', 'aja', 'doang', 'dong', 'nih', 'sih',
        'banget', 'bgt', 'gak', 'ga', 'nggak', 'gk', 'kk', 'pak', 'bu', 'mas', 'mbak',
        'aku', 'kamu', 'dia', 'mereka', 'kita', 'kami', 'anda', 'lu', 'gua', 'lo',
        'udah', 'udh', 'ud', 'sdh', 'sudh', 'jg', 'jga', 'jua', 'org', 'orang'
    ]
    stopwords = set(extra_stopwords)
    
    # Penentuan colormap berdasarkan sentimen (Netral menggunakan tema kekuningan)
    if sentiment == 'Positif':
        cmap = 'viridis'
    elif sentiment == 'Netral':
        cmap = 'Wistia' 
    else:
        cmap = 'Reds'
        
    try:
        wordcloud = WordCloud(
            width=600,
            height=400,
            background_color='rgba(0,0,0,0)',
            mode='RGBA',
            max_words=max_words,
            stopwords=stopwords,
            colormap=cmap,
            random_state=42,
            prefer_horizontal=0.7
        ).generate(all_text)
        
        img_buffer = io.BytesIO()
        wordcloud.to_image().save(img_buffer, format='PNG')
        img_buffer.seek(0)
        
        img_base64 = base64.b64encode(img_buffer.getvalue()).decode('utf-8')
        
        words = re.findall(r'\b[a-z]+\b', all_text.lower())
        word_freq = Counter(words)
        
        for sw in stopwords:
            if sw in word_freq:
                del word_freq[sw]
        
        top_words = word_freq.most_common(10)
        
        return {
            'image': img_base64,
            'top_words': top_words,
            'total_words': len(words)
        }
    except Exception as e:
        print(f"Error generating word cloud: {e}")
        return {'image': None, 'top_words': [], 'total_words': 0}


# ==========================================
# ROUTES
# ==========================================

@app.route('/')
def index():
    total = len(df_raw)
    neg   = int((df_raw['sentimen']=='Negatif').sum())
    net   = int((df_raw['sentimen']=='Netral').sum())
    pos   = int((df_raw['sentimen']=='Positif').sum())
    kesimpulan = generate_kesimpulan(df_raw)

    app_stats = []
    for ap in APPS:
        sub   = df_raw[df_raw['aplikasi']==ap]
        n     = len(sub)
        neg_n = int((sub['sentimen']=='Negatif').sum())
        net_n = int((sub['sentimen']=='Netral').sum())
        pos_n = int((sub['sentimen']=='Positif').sum())
        app_stats.append({
            'name': ap, 
            'total': n, 
            'negatif': neg_n, 
            'netral': net_n,
            'positif': pos_n,
            'neg_pct': round(neg_n/n*100,1) if n > 0 else 0,
            'net_pct': round(net_n/n*100,1) if n > 0 else 0,
            'pos_pct': round(pos_n/n*100,1) if n > 0 else 0,
            'color': COLORS[ap]
        })

    aspek_counts = {k: int(v) for k, v in df_raw['aspek'].value_counts().items()}
    
    return render_template('index.html', 
        total=total, 
        neg=neg, 
        net=net,
        pos=pos,
        neg_pct=round(neg/total*100,1) if total > 0 else 0, 
        net_pct=round(net/total*100,1) if total > 0 else 0,
        pos_pct=round(pos/total*100,1) if total > 0 else 0,
        app_stats=app_stats, 
        aspek_counts=aspek_counts,
        kesimpulan=kesimpulan, 
        colors=COLORS,
        app_colors_list=APP_COLORS_LIST,
        aspect_colors_list=ASPECT_COLORS_LIST
    )


@app.route('/perbandingan')
def perbandingan():
    return render_template('perbandingan.html', 
        apps=APPS, 
        aspeks=ASPEKS, 
        colors=COLORS,
        app_colors_list=APP_COLORS_LIST,
        aspect_colors_list=ASPECT_COLORS_LIST
    )


@app.route('/aspek')
def aspek():
    return render_template('aspek.html', 
        apps=APPS, 
        aspeks=ASPEKS, 
        colors=COLORS,
        app_colors_list=APP_COLORS_LIST,
        aspect_colors_list=ASPECT_COLORS_LIST
    )


@app.route('/tentang')
def tentang():
    # ==========================================
    # DATA STATISTIK UNTUK HALAMAN TENTANG
    # ==========================================
    total_data = len(df_raw)
    total_positif = int((df_raw['sentimen']=='Positif').sum())
    total_netral = int((df_raw['sentimen']=='Netral').sum())
    total_negatif = int((df_raw['sentimen']=='Negatif').sum())
    
    aspek_dist = {}
    for asp in ASPEKS:
        count = int((df_raw['aspek']==asp).sum())
        aspek_dist[asp] = count
    
    app_dist = {}
    for ap in APPS:
        count = int((df_raw['aplikasi']==ap).sum())
        app_dist[ap] = count
    
    model_accuracy = 82.94
    
    model_info = {
        'accuracy': model_accuracy,
        'precision': 0.83,
        'recall': 0.83,
        'f1_score': 0.83,
        'roc_auc': 0.9375,
        'architecture': 'LSTM dengan Embedding (100 dimensi) - Multi-Class Softmax',
        'vocab_size': 4000,
        'max_length': 43,
        'epochs': 20,
        'batch_size': 16
    }
    
    return render_template('tentang.html',
        colors=COLORS,
        app_colors_list=APP_COLORS_LIST,
        aspect_colors_list=ASPECT_COLORS_LIST,
        total_data=total_data,
        total_positif=total_positif,
        total_netral=total_netral,
        total_negatif=total_negatif,
        aspek_dist=aspek_dist,
        app_dist=app_dist,
        model_info=model_info,
        apps=APPS,
        aspeks=ASPEKS
    )


# ==========================================
# HALAMAN DATASET (BARU)
# ==========================================

@app.route('/dataset')
def dataset():
    data = df_raw.copy()
    total = len(df_raw)
    return render_template('dataset.html',
        data=data,
        total=total,
        colors=COLORS
    )


# ==========================================
# API ENDPOINTS
# ==========================================

@app.route('/api/overview')
def api_overview():
    total = len(df_raw)
    return jsonify({
        'total': total,
        'negatif': int((df_raw['sentimen']=='Negatif').sum()),
        'netral': int((df_raw['sentimen']=='Netral').sum()),
        'positif': int((df_raw['sentimen']=='Positif').sum()),
        'per_app':   {ap: int((df_raw['aplikasi']==ap).sum()) for ap in APPS},
        'per_aspek': {a:  int((df_raw['aspek']==a).sum())     for a  in ASPEKS},
        'app_colors': {ap: COLORS[ap] for ap in APPS},
        'aspect_colors': {asp: COLORS[asp] for asp in ASPEKS}
    })


@app.route('/api/sentimen_per_app')
def api_sentimen_per_app():
    result = {}
    for ap in APPS:
        sub = df_raw[df_raw['aplikasi']==ap]['sentimen'].value_counts()
        result[ap] = {
            'Positif': int(sub.get('Positif',0)), 
            'Netral': int(sub.get('Netral',0)),
            'Negatif': int(sub.get('Negatif',0)),
            'color': COLORS[ap]
        }
    return jsonify(result)


@app.route('/api/aspek_per_app')
def api_aspek_per_app():
    result = {}
    for ap in APPS:
        sub = df_raw[df_raw['aplikasi']==ap]['aspek'].value_counts()
        result[ap] = {a: int(sub.get(a, 0)) for a in ASPEKS}
    return jsonify(result)


@app.route('/api/sentimen_per_aspek')
def api_sentimen_per_aspek():
    result = {}
    for asp in ASPEKS:
        sub = df_raw[df_raw['aspek']==asp]['sentimen'].value_counts()
        result[asp] = {
            'Positif': int(sub.get('Positif',0)), 
            'Netral': int(sub.get('Netral',0)),
            'Negatif': int(sub.get('Negatif',0)),
            'color': COLORS[asp]
        }
    return jsonify(result)


@app.route('/api/aspek_sentimen_app/<app_name>')
def api_aspek_sentimen_app(app_name):
    sub = df_raw[df_raw['aplikasi']==app_name]
    result = {}
    for asp in ASPEKS:
        s = sub[sub['aspek']==asp]['sentimen'].value_counts()
        result[asp] = {
            'Positif': int(s.get('Positif',0)), 
            'Netral': int(s.get('Netral',0)),
            'Negatif': int(s.get('Negatif',0)),
            'color': COLORS[asp]
        }
    return jsonify(result)


# ==========================================
# API WORD CLOUD
# ==========================================

@app.route('/api/wordcloud')
def api_wordcloud():
    """Generate word cloud untuk positif, netral, dan negatif"""
    positif_data = generate_wordcloud_data(df_raw, sentiment='Positif')
    netral_data  = generate_wordcloud_data(df_raw, sentiment='Netral')
    negatif_data = generate_wordcloud_data(df_raw, sentiment='Negatif')
    return jsonify({
        'positif': positif_data,
        'netral': netral_data,
        'negatif': negatif_data
    })


if __name__ == '__main__':
    app.run(debug=True, port=5000)