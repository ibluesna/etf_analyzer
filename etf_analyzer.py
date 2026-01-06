import yfinance as yf
import pandas as pd
import os

# KOREAN_ETF_TRANSLATOR = {
#     # S&P500 지수 추종
#     "ACE 미국S&P500": "VOO",
#     "KODEX 미국S&P500(H)": "VOO",
    
#     # 나스닥100 지수 추종
#     "ACE 미국나스닥100": "QQQ",
#     "KODEX 미국나스닥100(H)": "QQQ",
    
#     # 미국배당다우존스 (SCHD와 동일 지수)
#     "ACE 미국배당다우존스": "SCHD",
#     "SOL 미국배당 다우존스(H)": "SCHD",
    
#     # 특수 지수 (동일가중, 배당귀족, 와이드모트 등)
#     "TIGER 미국S&P500동일가중": "RSP",     # S&P500 Equal Weight
#     "ACE 미국WideMoat동일가중": "MOAT",    # Morningstar Wide Moat
#     "TIGER 미국S&P500배당귀족": "NOBL",    # S&P500 Dividend Aristocrats
#     "KODEX 미국러셀2000(H)": "IWM"         # Russell 2000
# }

SECTOR_TRANSLATOR = {
    'technology': '기술(IT)',
    'healthcare': '헬스케어',
    'financial_services': '금융',
    'consumer_cyclical': '경기소비재',
    'industrials': '산업재',
    'communication_services': '통신 서비스',
    'consumer_defensive': '필수소비재',
    'energy': '에너지',
    'utilities': '유틸리티',
    'basic_materials': '원자재',
    'realestate': '부동산'
}

class ETFAnalyzer:
    def __init__(self):
        self.all_etf_sectors = {}
        self.all_etf_market_price = {}
        self.currency = yf.Ticker("USDKRW=X").info.get('regularMarketPrice')

    def fetch_currency(self, manual_currency):
        prev_currency = self.currency
        if manual_currency:
            current_currency = manual_currency
        else:
            current_currency = yf.Ticker("USDKRW=X").info.get('regularMarketPrice')
            self.currency = current_currency
        print(f"이전 환율: {prev_currency} -> 현재 적용 환율: {self.currency}")
        
    def fetch_ticker(self, ticker_symbol, shares=1):
        symbol = ticker_symbol.upper()
        if symbol in self.all_etf_sectors:
            return True
        
        try:    
            self.etf = yf.Ticker(symbol)            
            sectors = self.etf.get_funds_data().sector_weightings
            
            if sectors:
                self.all_etf_sectors[symbol] = sectors
                self.all_etf_market_price[symbol] = [self.etf.info.get('regularMarketPrice'), shares]
                return True
            else:
                print(f"{symbol}: 섹터 데이터가 존재하지 않습니다.")

        except Exception as e:
            print(f" 티커가 정확한지 확인해 주세요. (에러: {e})")
            return False
    
    def get_all_regular_marketprice(self):
            print("\n" + "="*50)
            print(f"{'티커':<8} | {'현재가':>7} | {'보유수량':>5} | {'평가금액':>7}")
            print("-" * 50)
            
            for ticker, value in self.all_etf_market_price.items():
                price = value[0] if value[0] is not None else 0
                shares = value[1]
                total = price * shares
                print(f"{ticker:<10} | ${price:>9.2f} | {shares:>7}주 | ${total:>11.2f}")
                
            print("="*50)

    def get_portfolio_table(self):
        current_portfolio = []
        for ticker, value in self.all_etf_market_price.items():
            price = value[0]
            shares = value[1]
            current_portfolio.append(
                {'티커': ticker,
                 '보유 수량': shares,
                 '현재가($)': price,
                 '평가금액($)': price*shares,
                 '평가금액(원)': price*shares*self.currency,
                }
            )

        df = pd.DataFrame(current_portfolio)
        df['비중(%)'] = (df['평가금액(원)'] / df['평가금액(원)'].sum())*100
        formatted_df = df.copy()
        formatted_df['현재가($)'] = df['현재가($)'].map("{:,.2f}$".format)
        formatted_df['평가금액($)'] = df['평가금액($)'].map("{:,.2f}$".format)
        formatted_df['평가금액(원)'] = df['평가금액(원)'].map("{:,.0f}원".format)
        formatted_df['비중(%)'] = df['비중(%)'].map("{:.1f}%".format)

        formatted_df.set_index('티커', inplace=True)

        col_width = 12
        val_width = 18

        def get_visual_width(text):
            # 한글(EUC-KR 기준 2바이트)은 2, 나머지는 1로 계산
            return sum(2 if ord(c) > 127 else 1 for c in text)

        def get_padding(text, width):
            return " " * (width - get_visual_width(text))

        header_name = '포트폴리오'
        header = f"{header_name}{get_padding(header_name, col_width)}"
        for col in formatted_df.columns:
            header += f" | {get_padding(col, val_width)}{col}"

        line_count = get_visual_width(header)        
        print("\n" + "=" * line_count)
        print(header)
        print("-" * line_count)


        for ticker_name, row in formatted_df.iterrows():
            line = f"{ticker_name}{get_padding(ticker_name, col_width)}"
            for val in row:
                val_str = str(val)
                line += f" | {get_padding(val_str, val_width)}{val_str}"
            print(line)

        print("=" * line_count)

    def get_top_holdings(self):
        return self.data.top_holdings

    def get_description(self):
        return self.data.description

    def get_sector_weightings(self):
        for symbol, sectors in self.all_etf_sectors.items():
            print(f"ETF Ticker: {symbol}")
            if sectors:
                sorted_sectors = sorted(sectors.items(), key=lambda x: x[1], reverse=True)
                print(f"\n {'[섹터명]':<15} | {'[비중]':>8}")
                print("-" * 35)
                
                for key, value in sorted_sectors:
                    if value > 0:
                        korean_name = SECTOR_TRANSLATOR.get(key, key.replace('_', ' ').title())
                        kor_len = len(korean_name.encode('euc-kr')) 
                        padding = " " * (18 - kor_len)
                        print(f"{korean_name}{padding} | {value*100:>7.2f}%")
            else:
                print("섹터 비중 데이터를 찾을 수 없습니다.")

    def get_all_sector_weightings(self):
            if not self.all_etf_sectors:
                return

            df = pd.DataFrame(self.all_etf_sectors)
            df.index = [SECTOR_TRANSLATOR.get(i, i) for i in df.index]
            df['섹터별 비중'] = df.sum(axis=1)/len(df.columns)
            col_width = 9
            formatted_df = df.map(lambda x: f"{x*100:>{col_width-1}.2f}%" if pd.notnull(x) else "   0.00%")
            header_name = '[섹터명]'
            header_len = len(header_name.encode('euc-kr'))
            padding = " "*(17-header_len)

            header = f"{header_name}{padding}"
            for col in formatted_df.columns:
                header += f" | {col:^{col_width}}"
            print(header)
            print("-" * (len(header) + col_width))

            for sector_name, row in formatted_df.iterrows():
                kor_len = len(sector_name.encode('euc-kr')) 
                padding = " " * (17 - kor_len) 

                line = f"{sector_name}{padding}"
                for val in row:
                    line += f" | {val}"
                print(line)
            print("=" * (len(header) + col_width))
            
    def display_ticker_lists(self):        
        symbol_list = []
        for symbol in self.all_etf_sectors.keys():
            symbol_list.append(symbol)    
        print(f"ETF Ticker: {symbol_list}")


if __name__ == "__main__":
    analyzer = ETFAnalyzer()
    while True:
        print("\n" + "="*40)
        print("[종료: q, 현재까지 모은 목록 보기: s]")
        user_input = input("ETF Ticker를 입력하세요.: ").strip().upper()

        if user_input.lower() == 'q':
            print("프로그램을 종료합니다.")
            break

        if user_input.lower() == 's':
            if not analyzer.all_etf_market_price:
                print("입력된 티커가 없습니다.")
            else:
                analyzer.display_ticker_lists()
            continue

        user_input_shares = input(f"{user_input}의 수량을 입력하세요.: ").strip()

        try:
            shares = float(user_input_shares)

            if shares <= 0:
                print("[Error]: 주식 수는 0보다 커야 합니다.")
                continue

            if analyzer.fetch_ticker(user_input, shares):
                analyzer.get_portfolio_table()
                analyzer.get_all_sector_weightings()
            
        except ValueError:
            print("[Error]: 유효한 숫자를 입력해 주세요. (예: 10, 0.7)")
        except Exception as e:
            print(f"[Error]: 오류 발생: {e}")