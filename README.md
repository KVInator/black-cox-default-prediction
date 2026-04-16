# black-cox-default-prediction
 Predicting early defaults in corporate bonds using the Black-Cox Model, incorporating stochastic interest rates and volatility

# Early Default Prediction under the Black-Cox Framework

A structural credit risk project that models **early default as a first-passage event**, rather than only checking solvency at maturity. The repository combines a Black-Cox style barrier framework with Monte Carlo simulation, volatility and rate sensitivity analysis, and a cross-sectional universe of calibrated firm scenarios.

This project was built to answer a practical question:

> How do leverage, asset volatility, and interest-rate conditions affect the probability that a firm breaches its default barrier before debt maturity?

---

## Project Summary

Classical terminal-default models can understate credit risk by ignoring the possibility that a firm becomes distressed **before** maturity. This repository implements a Black-Cox style setup in which default occurs when firm asset value falls below a barrier at any point along the path.

The project focuses on four things:

- simulating firm asset dynamics under geometric Brownian motion
- modeling **early default** through barrier crossing
- testing sensitivity to volatility and rate shocks
- extending the baseline setup with **stochastic volatility**

The result is a clean, reproducible proof-of-concept for structural credit risk analysis.

---

## What This Repository Covers

- **Baseline Black-Cox structural credit model**
- **Monte Carlo estimation** of early and terminal default probabilities
- **Volatility sweep** analysis
- **Interest-rate sensitivity** under deterministic and stochastic rate barriers
- **Stochastic volatility extension**
- **Cross-sectional risk comparison** across calibrated firm scenarios

---

## Key Takeaways

### Focal scenario (`base_case`)
The calibrated focal scenario was designed to sit in a meaningful distress region rather than an unrealistically safe one.

- **Early default probability:** about **16%**
- **Terminal default probability:** about **9%**
- **Initial asset / barrier ratio:** **1.35x**
- **Horizon:** **1.5 years**

This is the behavior expected in a Black-Cox framework: **early default risk exceeds terminal default risk**, because the firm can hit the barrier before maturity.

### Volatility sensitivity
For the focal scenario, increasing asset volatility from **10% to 25%** raised early default probability from roughly **2%** to nearly **39%**, while terminal default probability rose from about **1%** to about **23%**.

### Rate sensitivity
A **150 bps** parallel rate shock increased early default probability from roughly **16%** to roughly **19%** under the deterministic-barrier setup, with a slightly lower but directionally similar response under the stochastic-rate version.

### Stochastic volatility extension
Raising long-run volatility from **16%** to **24%** increased early default probability from roughly **17%** to roughly **29%**, while terminal default probability also rose materially.

---

## Methodology

### 1. Asset dynamics
Firm asset value is modeled as a stochastic process under geometric Brownian motion.

- asset drift controls expected growth
- asset volatility controls dispersion of firm value paths
- default occurs once the asset path falls below the barrier

### 2. Black-Cox default logic
Unlike terminal-default frameworks, this setup treats default as a **first-passage event**. That distinction matters because firms can become distressed **before** maturity, even if they might have survived at the final date.

### 3. Barrier construction
The baseline barrier grows over time with the interest-rate environment. Separate experiments compare:

- **deterministic barrier growth**
- **stochastic-rate barrier growth**
- **stochastic-volatility asset dynamics**

### 4. Monte Carlo simulation
For each scenario, thousands of asset paths are simulated. The model then estimates:

- early default probability
- terminal default probability
- default timing statistics
- convergence behavior

---

## Repository Structure

```text
black-cox-default-prediction/
│
├── data/
│   └── input/
│       └── firm_scenarios.csv
│
├── src/
│   ├── barrier.py
│   ├── black_cox.py
│   ├── config.py
│   ├── monte_carlo.py
│   ├── plots.py
│   ├── processes.py
│   └── utils.py
│
├── scripts/
│   ├── run_baseline.py
│   ├── run_volatility_sweep.py
│   ├── run_rate_sensitivity.py
│   ├── run_stochastic_volatility.py
│   └── run_all.py
│
├── results/
│   ├── figures/
│   └── tables/
│
└── tests/
    └── test_core_logic.py
```

---

## Scenario Design

The repository uses a **mixed scenario set**:

- a **calibrated focal case** (`base_case`) used for sensitivity analysis
- a broader set of **realistic firm-style scenarios** used for cross-sectional comparison

This separation is intentional. The focal case is calibrated to sit close enough to the distress boundary for the sensitivity experiments to be informative, while the broader scenario universe provides more realistic variation in leverage and volatility profiles.

---

## Results

### 1. Sample Asset Paths and Barrier Behavior

<table>
<tr>
<td width="58%">
<img src="results/figures/sample_asset_paths.png" alt="Sample Asset Paths vs Barrier" width="100%">
</td>
<td width="42%">

**What this figure shows**

This plot illustrates simulated asset paths for the focal scenario against the default barrier over a **1.5-year** horizon.

**What is happening**

The firm starts above the barrier, but not by an extreme margin. Many paths remain solvent, while a visible subset drifts toward distress. This is the right region for a Black-Cox analysis: the firm is not so safe that default is impossible, and not so weak that default becomes trivial.

**Conclusion**

The focal scenario is calibrated in a useful middle zone, making it a credible anchor for sensitivity analysis.

</td>
</tr>
</table>

---

### 2. Volatility Sweep

<table>
<tr>
<td width="58%">
<img src="results/figures/default_probability_vs_volatility.png" alt="Default Probability vs Asset Volatility" width="100%">
</td>
<td width="42%">

**What this figure shows**

This chart measures how early and terminal default probabilities change as asset volatility increases from **10%** to **25%**.

**What is happening**

Early default probability rises sharply across the grid, while terminal default probability also increases but remains lower throughout.

**Conclusion**

The model exhibits the expected structural-credit behavior: higher asset volatility materially increases the probability of barrier breach. Early default risk remains consistently above terminal default risk, reinforcing the value of the first-passage framework.

</td>
</tr>
</table>

---

### 3. Rate Sensitivity

<table>
<tr>
<td width="58%">
<img src="results/figures/default_probability_vs_rate_shift.png" alt="Early Default Probability vs Rate Shock" width="100%">
</td>
<td width="42%">

**What this figure shows**

This experiment applies parallel rate shocks of **0 to 150 bps** and compares two barrier constructions:

- deterministic rate barrier
- stochastic-rate barrier

**What is happening**

Both curves slope upward. The deterministic barrier version produces a slightly larger increase in early default probability, while the stochastic-rate barrier smooths the response.

**Conclusion**

The focal firm is meaningfully rate-sensitive, though volatility remains the larger driver of distress risk.

</td>
</tr>
</table>

---

### 4. Leverage-Volatility Interaction Heatmap

<table>
<tr>
<td width="58%">
<img src="results/figures/pd_heatmap_leverage_volatility.png" alt="Early Default Heatmap" width="100%">
</td>
<td width="42%">

**What this figure shows**

The heatmap maps early default probability across different combinations of:

- initial asset / barrier ratio
- asset volatility

**What is happening**

Default risk rises sharply as leverage increases and as volatility rises. Firms starting very close to the barrier remain highly vulnerable across the grid, while those with more distance to default are substantially more resilient.

**Conclusion**

Leverage and volatility interact strongly. Distress risk is not driven by one variable alone; barrier proximity and asset uncertainty jointly determine the default profile.

</td>
</tr>
</table>

---

### 5. Monte Carlo Convergence

<table>
<tr>
<td width="58%">
<img src="results/figures/mc_convergence_baseline.png" alt="Monte Carlo Convergence" width="100%">
</td>
<td width="42%">

**What this figure shows**

This plot tracks the running estimate of focal early default probability as the number of simulated paths increases.

**What is happening**

The estimate is noisy with a small number of paths, then stabilizes around the final reported default probability as the simulation size approaches **20,000 paths**.

**Conclusion**

The simulation output is numerically stable. The focal default estimate is not being driven by small-sample Monte Carlo noise.

</td>
</tr>
</table>

---

### 6. Stochastic Volatility Extension

<table>
<tr>
<td width="58%">
<img src="results/figures/stochastic_vs_constant_volatility.png" alt="Default Probability vs Long-Run Volatility" width="100%">
</td>
<td width="42%">

**What this figure shows**

This chart studies the effect of varying **long-run volatility** in the stochastic-volatility extension.

**What is happening**

As long-run volatility increases, both early and terminal default probabilities rise. The early default curve remains more sensitive throughout.

**Conclusion**

The stochastic-volatility extension preserves the same broad message as the baseline model: more persistent volatility leads to meaningfully higher default risk.

</td>
</tr>
</table>

---

## Reproducibility

### Install dependencies

```bash
pip install -r requirements.txt
```

### Run all experiments

```bash
python scripts/run_all.py
```

### Run individual experiments

```bash
python scripts/run_baseline.py
python scripts/run_volatility_sweep.py
python scripts/run_rate_sensitivity.py
python scripts/run_stochastic_volatility.py
```

Outputs are written to:

- `results/tables/`
- `results/figures/`

---

## Main Outputs

### Tables
- `baseline_results.csv`
- `volatility_sweep.csv`
- `rate_sensitivity_results.csv`
- `stochastic_volatility_results.csv`
- `volatility_leverage_heatmap.csv`

### Figures
- `sample_asset_paths.png`
- `default_probability_vs_volatility.png`
- `default_probability_vs_rate_shift.png`
- `pd_heatmap_leverage_volatility.png`
- `mc_convergence_baseline.png`
- `stochastic_vs_constant_volatility.png`

---

## Why This Project Matters

This repository demonstrates practical capability in:

- structural credit modeling
- Monte Carlo simulation
- quantitative sensitivity analysis
- translating financial theory into reproducible Python code
- communicating model behavior through interpretable visuals

For recruiter and interview purposes, the value of the project is not just that it implements a Black-Cox setup, but that it does so in a way that is:

- logically structured
- numerically reproducible
- visually interpretable
- honest about both insights and limitations

---

## Limitations

This is a **proof-of-concept structural credit project**, not a market-calibrated credit pricing engine.

Important limitations include:

- firm scenarios are calibrated rather than fully market-implied
- asset value is modeled with simplified stochastic dynamics
- recovery, liquidity effects, covenant structure, and jump risk are not modeled explicitly
- results are sensitive to barrier design and parameter choices

These limitations are acceptable for the objective of the project, which is to study the mechanics of structural default risk rather than to build a production credit system.

---

## Possible Extensions

- calibrate barriers from more detailed debt term structures
- add jump-diffusion asset processes
- compare Black-Cox against Merton-style terminal-default estimates
- introduce historical or market-based calibration of asset volatility
- link simulated default probabilities to observed credit spreads

---

## Author

**Kartik Vij**  
Dual Degree, IIT Kharagpur  
Chemical Engineering and Financial Engineering

Interested in quantitative finance, trading, derivatives, and applied risk modeling.