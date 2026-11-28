import os
import stripe
import openai
from flask import Flask, render_template, request, jsonify, redirect

app = Flask(__name__)
# Configure Stripe
stripe.api_key = os.environ.get('STRIPE_SECRET_KEY')

# Configure OpenAI
def get_openai_client():
    return openai.OpenAI(api_key=os.environ.get('OPENAI_API_KEY'))

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/create-checkout-session', methods=['POST'])
def create_checkout_session():
    try:
        checkout_session = stripe.checkout.Session.create(
            line_items=[
                {
                    'price': os.environ.get('STRIPE_PRICE_ID', 'price_12345'),
                    'quantity': 1,
                },
            ],
            mode='subscription',
            success_url='http://localhost:5000/success',
            cancel_url='http://localhost:5000/cancel',
        )
    except Exception as e:
        return str(e), 400

    return redirect(checkout_session.url, code=303)

@app.route('/generate', methods=['POST'])
def generate_content():
    data = request.get_json()
    topic = data.get('topic')
    
    if not topic:
        return jsonify({'content': 'Please provide a topic.'}), 400

    try:
        client = get_openai_client()
        response = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[{"role": "user", "content": f"Write a blog post about: {topic}"}]
        )
        generated_text = response.choices[0].message.content
    except Exception as e:
        return jsonify({'content': f"Error: {str(e)}"}), 500

    return jsonify({'content': generated_text})

if __name__ == '__main__':
    app.run(debug=True)
