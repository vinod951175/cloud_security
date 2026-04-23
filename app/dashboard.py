from flask import Flask, render_template, jsonify
from elasticsearch import Elasticsearch
import os

app = Flask(__name__)

ELASTICSEARCH_URL = os.environ.get('ELASTICSEARCH_URL', 'http://elasticsearch:9200')
client = Elasticsearch([ELASTICSEARCH_URL])

@app.route('/')
def index():
    return "AWS Cloud Security Monitoring Dashboard - sample UI placeholder"

@app.route('/api/alerts')
def alerts():
    try:
        response = client.search(
            index='security-findings',
            body={
                'sort': [{'@timestamp': {'order': 'desc'}}],
                'size': 20,
                'query': {'match_all': {}}
            }
        )
        hits = [hit['_source'] for hit in response['hits']['hits']]
        return jsonify(hits)
    except Exception as err:
        return jsonify({'error': str(err)}), 500

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=8080)
