#!/usr/bin/env bash
# Backtest'te kullanılan herkese açık gerçek OHLC test verilerini indirir.
# Kaynak: github.com/kernc/backtesting.py (backtesting/test/). Veriler depoya eklenmez.
set -euo pipefail
mkdir -p veri
for f in EURUSD GOOG; do
  curl -sSfL -o "veri/$f.csv" "https://raw.githubusercontent.com/kernc/backtesting.py/master/backtesting/test/$f.csv"
done
echo "veri/EURUSD.csv (1h) ve veri/GOOG.csv (1d) indirildi."
