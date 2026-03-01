from flask import Blueprint, render_template, request, jsonify, session
from ..services.nlp_engine import simple_intent
from ..services.disease_lookup import find_disease_by_name

chatbot_bp = Blueprint('chatbot', __name__, url_prefix='/chat')


@chatbot_bp.route('/', methods=['GET'])
def chat():
    username = session.get('username')
    return render_template('chatbot.html', username=username)


@chatbot_bp.route('/ask', methods=['POST'])
def ask():
    try:
        data = request.json or {}
        question = data.get('question', '').strip()
        print(f"DEBUG - Received question: '{question}'")
        
        # Run intent detection
        intent = simple_intent(question)
        print(f"DEBUG - Detected intent: {intent}")
        
        if intent['type'] == 'disease_lookup':
            print(f"DEBUG - Looking up disease: '{intent['value']}'")
            disease = find_disease_by_name(intent['value'])
            print(f"DEBUG - Found disease: {disease}")
            
            if disease:
                # Return structured JSON
                return jsonify({
                    'answer': {
                        'type': 'disease_info',
                        'name': disease.get('name', 'Unknown'),
                        'symptoms': disease.get('symptoms', 'N/A'),
                        'prevention': disease.get('prevention', 'N/A'),
                        'treatment': disease.get('treatment', 'N/A')
                    }
                })
            else:
                return jsonify({
                    'answer': {
                        'type': 'not_found',
                        'message': f"No information found for '{intent['value']}'"
                    }
                })
        
        # Fallback for non-disease questions
        return jsonify({
            'answer': {
                'type': 'general',
                'message': "I'm not sure how to answer that health question."
            }
        })

    except Exception as e:
        print(f"DEBUG - Error: {str(e)}")
        return jsonify({
            'answer': {
                'type': 'error',
                'message': f"Error: {str(e)}"
            }
        })
