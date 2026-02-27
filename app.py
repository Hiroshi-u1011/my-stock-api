import yfinance as yf
import pandas as pd
from flask import Flask, request, jsonify
from flask_cors import CORS

app = Flask(__name__)
# WordPressからのアクセスを許可するための設定
CORS(app)

def get_stock_data_for_wp(symbol, frontend_period="1mo"):
    try:
        ticker = yf.Ticker(symbol)
        fast_info = ticker.fast_info
        current_price = fast_info.last_price
        prev_price = fast_info.previous_close

        period_map = {
            '1m':  {'period': '1d',  'interval': '1m'},
            '5m':  {'period': '1d',  'interval': '5m'},
            '1h':  {'period': '1mo', 'interval': '1h'},
            '1d':  {'period': '1d',  'interval': '1m'},
            '1wk': {'period': '5d',  'interval': '15m'},
            '1mo': {'period': '1mo', 'interval': '1d'},
            '3mo': {'period': '3mo', 'interval': '1d'},
            '6mo': {'period': '6mo', 'interval': '1d'},
            '1y':  {'period': '1y',  'interval': '1d'},
            '5y':  {'period': '5y',  'interval': '1wk'},
            '10y': {'period': '10y', 'interval': '1mo'}
        }
        yf_params = period_map.get(frontend_period, {'period': '1mo', 'interval': '1d'})
        
        hist = ticker.history(period=yf_params['period'], interval=yf_params['interval'])
        dates = []
        prices = []
        
        if not hist.empty:
            hist.index = hist.index.tz_convert('Asia/Tokyo')
            for timestamp, row in hist.iterrows():
                if yf_params['interval'] in ['1d', '1wk', '1mo']:
                    dates.append(timestamp.strftime('%m/%d'))
                else:
                    dates.append(timestamp.strftime('%H:%M'))
                prices.append(round(row['Close'], 1))

        return {
            "currentPrice": round(current_price, 1) if current_price else 0,
            "prevPrice": round(prev_price, 1) if prev_price else 0,
            "dates": dates,
            "prices": prices
        }
    except Exception as e:
        return {"error": str(e)}

# ここがAPIのアクセス窓口になります
@app.route('/stock', methods=['GET'])
def stock_api():
    symbol = request.args.get('symbol', '7203.T')
    period = request.args.get('period', '1mo')
    data = get_stock_data_for_wp(symbol, period)
    return jsonify(data)

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=10000)