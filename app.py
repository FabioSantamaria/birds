import streamlit as st
import pandas as pd
import random
import requests
from PIL import Image
import os
import io

# Configuración opcional para IA (descomenta y configura según tu preferencia)
# import google.generativeai as genai
# import openai

def create_sample_csv():
    """Crea un archivo CSV de ejemplo si no existe"""
    sample_data = {
        'imagen_url': [
            'https://upload.wikimedia.org/wikipedia/commons/thumb/f/f3/Erithacus_rubecula_with_cocked_head.jpg/256px-Erithacus_rubecula_with_cocked_head.jpg',
            'https://upload.wikimedia.org/wikipedia/commons/thumb/6/6e/Passer_domesticus_male_%2815%29.jpg/256px-Passer_domesticus_male_%2815%29.jpg',
            'https://upload.wikimedia.org/wikipedia/commons/thumb/3/32/House_Finch_male_RWD.jpg/256px-House_Finch_male_RWD.jpg',
            'https://upload.wikimedia.org/wikipedia/commons/thumb/4/40/Turdus_migratorius_-Michigan%2C_USA_-male-8.jpg/256px-Turdus_migratorius_-Michigan%2C_USA_-male-8.jpg',
            'https://upload.wikimedia.org/wikipedia/commons/thumb/5/53/Goldfinch_male_3.jpg/256px-Goldfinch_male_3.jpg'
        ],
        'nombre': [
            'Petirrojo',
            'Gorrión',
            'Pinzón',
            'Mirlo',
            'Jilguero'
        ]
    }
    df = pd.DataFrame(sample_data)
    df.to_csv('aves.csv', index=False)
    return df

def load_birds_data():
    """Carga los datos de las aves desde el CSV"""
    if not os.path.exists('aves.csv'):
        st.info("📁 Creando archivo de datos de ejemplo...")
        return create_sample_csv()
    else:
        return pd.read_csv('aves.csv')

def get_hint(bird_name, hint_length=2):
    """Genera una pista mostrando las primeras letras del nombre"""
    if len(bird_name) <= hint_length:
        return bird_name
    hint = bird_name[:hint_length] + "_" * (len(bird_name) - hint_length)
    return hint

def get_ai_hint(bird_name):
    """Genera una pista usando IA (función opcional)"""
    # Esta función requiere configurar una API de IA
    # Ejemplo con Google Gemini (descomenta y configura tu API key):
    """
    try:
        genai.configure(api_key="TU_API_KEY_AQUI")
        model = genai.GenerativeModel('gemini-pro')
        prompt = f"Describe brevemente en español las características principales del ave llamada {bird_name}. Máximo 2 oraciones."
        response = model.generate_content(prompt)
        return response.text
    except Exception as e:
        return "❌ Error al generar pista con IA"
    """
    
    # Ejemplo con OpenAI (descomenta y configura tu API key):
    """
    try:
        openai.api_key = "TU_API_KEY_AQUI"
        response = openai.ChatCompletion.create(
            model="gpt-3.5-turbo",
            messages=[
                {"role": "user", "content": f"Describe brevemente en español las características principales del ave llamada {bird_name}. Máximo 2 oraciones."}
            ],
            max_tokens=100
        )
        return response.choices[0].message.content
    except Exception as e:
        return "❌ Error al generar pista con IA"
    """
    
    return "🤖 Función de IA no disponible. Configura tu API key para usar esta función."

def load_image_from_url(url):
    """Carga una imagen desde una URL"""
    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        image = Image.open(io.BytesIO(response.content))
        return image
    except Exception as e:
        st.error(f"❌ Error al cargar la imagen: {str(e)}")
        return None

def initialize_session_state():
    """Inicializa las variables de estado de la sesión"""
    if 'birds_df' not in st.session_state:
        st.session_state.birds_df = load_birds_data()
    
    if 'current_bird_index' not in st.session_state:
        st.session_state.current_bird_index = random.randint(0, len(st.session_state.birds_df) - 1)
    
    if 'score' not in st.session_state:
        st.session_state.score = 0
    
    if 'total_attempts' not in st.session_state:
        st.session_state.total_attempts = 0
    
    if 'show_hint' not in st.session_state:
        st.session_state.show_hint = False
    
    if 'show_ai_hint' not in st.session_state:
        st.session_state.show_ai_hint = False
    
    if 'game_message' not in st.session_state:
        st.session_state.game_message = ""
    
    if 'message_type' not in st.session_state:
        st.session_state.message_type = "info"

def get_current_bird():
    """Obtiene el ave actual"""
    return st.session_state.birds_df.iloc[st.session_state.current_bird_index]

def next_bird():
    """Selecciona la siguiente ave aleatoriamente"""
    st.session_state.current_bird_index = random.randint(0, len(st.session_state.birds_df) - 1)
    st.session_state.show_hint = False
    st.session_state.show_ai_hint = False
    st.session_state.game_message = ""
    st.session_state.message_type = "info"

def check_answer(user_answer, correct_answer):
    """Verifica si la respuesta del usuario es correcta"""
    if not user_answer.strip():
        return False, "⚠️ Por favor, introduce una respuesta."
    
    user_clean = user_answer.strip().lower()
    correct_clean = correct_answer.strip().lower()
    
    if user_clean == correct_clean:
        st.session_state.score += 1
        st.session_state.total_attempts += 1
        return True, f"🎉 ¡Correcto! Es un {correct_answer}."
    else:
        st.session_state.total_attempts += 1
        return False, f"❌ Incorrecto. La respuesta correcta es: {correct_answer}"

def main():
    """Función principal de la aplicación"""
    # Configuración de la página
    st.set_page_config(
        page_title="🐦 Juego de las Aves",
        page_icon="🐦",
        layout="centered",
        initial_sidebar_state="collapsed"
    )
    
    # Inicializar estado de la sesión
    initialize_session_state()
    
    # Título y subtítulo
    st.title("🐦 Juego de las Aves")
    st.subheader("¿Puedes adivinar el nombre del ave?")
    
    # Mostrar puntuación
    if st.session_state.total_attempts > 0:
        accuracy = (st.session_state.score / st.session_state.total_attempts) * 100
        st.metric(
            label="📊 Puntuación", 
            value=f"{st.session_state.score}/{st.session_state.total_attempts}",
            delta=f"{accuracy:.1f}% de aciertos"
        )
    
    # Obtener ave actual
    current_bird = get_current_bird()
    
    # Mostrar imagen del ave
    st.markdown("### 📸 ¿Qué ave es esta?")
    
    image = load_image_from_url(current_bird['imagen_url'])
    if image:
        st.image(image, caption="🔍 Observa cuidadosamente esta ave", use_column_width=True)
    else:
        st.error("❌ No se pudo cargar la imagen del ave.")
        st.info(f"URL de la imagen: {current_bird['imagen_url']}")
    
    # Campo de entrada para la respuesta
    st.markdown("### ✍️ Tu respuesta:")
    user_answer = st.text_input(
        "Escribe el nombre del ave:",
        placeholder="Ejemplo: Petirrojo",
        key="user_input"
    )
    
    # Botones de acción
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        if st.button("📤 Enviar respuesta", type="primary"):
            is_correct, message = check_answer(user_answer, current_bird['nombre'])
            st.session_state.game_message = message
            st.session_state.message_type = "success" if is_correct else "error"
    
    with col2:
        if st.button("💡 Obtener pista"):
            st.session_state.show_hint = True
    
    with col3:
        if st.button("🤖 Pista con IA"):
            st.session_state.show_ai_hint = True
    
    with col4:
        if st.button("⏭️ Siguiente ave"):
            next_bird()
            st.rerun()
    
    # Mostrar mensajes del juego
    if st.session_state.game_message:
        if st.session_state.message_type == "success":
            st.success(st.session_state.game_message)
        elif st.session_state.message_type == "error":
            st.error(st.session_state.game_message)
        else:
            st.info(st.session_state.game_message)
    
    # Mostrar pistas
    if st.session_state.show_hint:
        hint = get_hint(current_bird['nombre'])
        st.info(f"💡 **Pista:** {hint}")
    
    if st.session_state.show_ai_hint:
        ai_hint = get_ai_hint(current_bird['nombre'])
        st.info(f"🤖 **Pista con IA:** {ai_hint}")
    
    # Información adicional
    st.markdown("---")
    st.markdown("### 📋 Instrucciones:")
    st.markdown("""
    1. 👀 Observa cuidadosamente la imagen del ave
    2. ✍️ Escribe el nombre que crees que es correcto
    3. 📤 Presiona "Enviar respuesta" para verificar
    4. 💡 Usa las pistas si necesitas ayuda
    5. ⏭️ Pasa a la siguiente ave cuando quieras
    """)
    
    # Información sobre el dataset
    with st.expander("📊 Información del dataset"):
        st.write(f"**Total de aves disponibles:** {len(st.session_state.birds_df)}")
        st.write("**Aves en el juego:**")
        for i, bird in enumerate(st.session_state.birds_df['nombre']):
            st.write(f"• {bird}")

if __name__ == "__main__":
    main()