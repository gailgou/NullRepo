export function findScoreRange(score, scoreRanges) {
  return scoreRanges.find(range => 
    score >= range.min_score && score <= range.max_score
  )
}

export function calculateLinearPosition(score, scoreRanges) {
  if (!scoreRanges || scoreRanges.length === 0) {
    return null
  }
  
  const sortedRanges = [...scoreRanges].sort((a, b) => a.min_score - b.min_score)
  
  const currentRange = findScoreRange(score, sortedRanges)
  if (!currentRange) {
    return null
  }
  
  const totalRatio = currentRange.dividend_ratio + currentRange.broad_market_ratio + 
                     currentRange.satellite_ratio + currentRange.cash_ratio
  if (Math.abs(totalRatio - 1) > 0.0001) {
    return null
  }
  
  const previousRange = sortedRanges[sortedRanges.indexOf(currentRange) - 1]
  
  if (!previousRange) {
    return {
      dividendRatio: currentRange.dividend_ratio,
      broadMarketRatio: currentRange.broad_market_ratio,
      satelliteRatio: currentRange.satellite_ratio,
      cashRatio: currentRange.cash_ratio,
      range: currentRange
    }
  }
  
  const rangeSize = currentRange.max_score - currentRange.min_score
  const progress = (score - currentRange.min_score) / rangeSize
  
  const ratio = {
    dividendRatio: previousRange.dividend_ratio + 
      (currentRange.dividend_ratio - previousRange.dividend_ratio) * progress,
    broadMarketRatio: previousRange.broad_market_ratio + 
      (currentRange.broad_market_ratio - previousRange.broad_market_ratio) * progress,
    satelliteRatio: previousRange.satellite_ratio + 
      (currentRange.satellite_ratio - previousRange.satellite_ratio) * progress,
    cashRatio: previousRange.cash_ratio + 
      (currentRange.cash_ratio - previousRange.cash_ratio) * progress
  }
  
  ratio.dividendRatio = Math.round(ratio.dividendRatio * 10000) / 10000
  ratio.broadMarketRatio = Math.round(ratio.broadMarketRatio * 10000) / 10000
  ratio.satelliteRatio = Math.round(ratio.satelliteRatio * 10000) / 10000
  ratio.cashRatio = Math.round(ratio.cashRatio * 10000) / 10000
  
  const total = ratio.dividendRatio + ratio.broadMarketRatio + ratio.satelliteRatio + ratio.cashRatio
  if (Math.abs(total - 1) > 0.0001) {
    const diff = 1 - total
    ratio.cashRatio = Math.round((ratio.cashRatio + diff) * 10000) / 10000
  }
  
  return {
    ...ratio,
    range: currentRange,
    previousRange
  }
}

export function calculatePositionAmounts(totalCapital, ratio) {
  if (!ratio) return null
  
  return {
    dividendAmount: Math.round(totalCapital * ratio.dividendRatio),
    broadMarketAmount: Math.round(totalCapital * ratio.broadMarketRatio),
    satelliteAmount: Math.round(totalCapital * ratio.satelliteRatio),
    cashAmount: Math.round(totalCapital * ratio.cashRatio)
  }
}

export function checkRebalanceNeeded(previousScore, newScore, threshold) {
  const scoreDiff = Math.abs(newScore - previousScore)
  return {
    needsRebalance: scoreDiff >= threshold,
    scoreDifference: scoreDiff,
    threshold
  }
}

export function calculateRebalanceDifferences(previousPosition, newPosition) {
  if (!previousPosition || !newPosition) return null
  
  return {
    dividendDiff: newPosition.dividendAmount - previousPosition.dividend_amount,
    broadMarketDiff: newPosition.broadMarketAmount - previousPosition.broad_market_amount,
    satelliteDiff: newPosition.satelliteAmount - previousPosition.satellite_amount,
    cashDiff: newPosition.cashAmount - previousPosition.cash_amount
  }
}
