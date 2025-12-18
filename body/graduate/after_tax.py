# 2025年中国个人所得税计算程序

# 七级超额累进税率表（全年应纳税所得额）
tax_rates = [
    (0, 36000, 0.03, 0),          # 不超过36000元的部分
    (36000, 144000, 0.1, 2520),   # 超过36000元至144000元的部分
    (144000, 300000, 0.2, 16920), # 超过144000元至300000元的部分
    (300000, 420000, 0.25, 31920), # 超过300000元至420000元的部分
    (420000, 660000, 0.3, 52920),  # 超过420000元至660000元的部分
    (660000, 960000, 0.35, 85920),  # 超过660000元至960000元的部分
    (960000, float('inf'), 0.45, 181920) # 超过960000元的部分
]

# 计算五险一金个人缴纳部分和公司缴纳的住房公积金
def calculate_social_security(monthly_salary):
    """
    计算五险一金个人缴纳部分和公司缴纳的住房公积金
    
    参数：
    monthly_salary: 月工资基数
    
    返回：
    (个人月缴纳总额, 公司月缴纳住房公积金)
    """
    # 个人缴纳比例
    pension_rate = 0.08      # 养老保险
    medical_rate = 0.02      # 医疗保险
    unemployment_rate = 0.002 # 失业保险
    housing_fund_rate = 0.12  # 住房公积金
    
    # 计算各部分
    pension = monthly_salary * pension_rate
    medical = monthly_salary * medical_rate
    unemployment = monthly_salary * unemployment_rate
    housing_fund_personal = monthly_salary * housing_fund_rate
    
    # 个人不缴纳工伤保险
    total_personal = pension + medical + unemployment + housing_fund_personal
    
    # 公司缴纳的住房公积金
    housing_fund_company = monthly_salary * housing_fund_rate
    
    return total_personal, housing_fund_company

# 计算个人所得税
def calculate_personal_income_tax(annual_income, social_security, special_deductions=0, other_deductions=0):
    """
    计算个人所得税
    
    参数：
    annual_income: 全年收入总额
    social_security: 全年专项扣除（五险一金）
    special_deductions: 全年专项附加扣除（子女教育、房贷利息等）
    other_deductions: 其他扣除
    
    返回：
    应纳税额
    """
    # 基本减除费用标准：每月5000元，全年60000元
    # 但用户5月入职，本年实际可扣除：5000 * 8 = 40000元
    basic_deduction = 5000 * 8  # 5-12月共8个月
    
    # 计算应纳税所得额
    taxable_income = annual_income - basic_deduction - social_security - special_deductions - other_deductions
    
    # 如果应纳税所得额为负数，不需要纳税
    if taxable_income <= 0:
        return 0
    
    # 根据税率表计算应纳税额
    tax = 0
    for start, end, rate, quick_deduction in tax_rates:
        if start < taxable_income <= end:
            tax = taxable_income * rate - quick_deduction
            break
    
    return tax

# 计算年终奖个税（单独计税方式）
def calculate_bonus_tax(bonus):
    """
    计算年终奖个税（单独计税方式）
    
    参数：
    bonus: 年终奖金额
    
    返回：
    年终奖应纳税额
    """
    # 年终奖单独计税的税率表
    bonus_rates = [
        (0, 36000, 0.03, 0),
        (36000, 144000, 0.1, 210),
        (144000, 300000, 0.2, 1410),
        (300000, 420000, 0.25, 2660),
        (420000, 660000, 0.3, 4410),
        (660000, 960000, 0.35, 7160),
        (960000, float('inf'), 0.45, 15160)
    ]
    
    # 确定适用税率和速算扣除数
    for start, end, rate, quick_deduction in bonus_rates:
        if start < bonus <= end:
            tax = bonus * rate - quick_deduction
            break
    
    return tax

# 比较年终奖单独计税和合并计税，选择最优方式
def calculate_optimal_bonus_tax(bonus, annual_income, social_security, special_deductions=0, other_deductions=0):
    """
    比较年终奖单独计税和合并计税，选择最优方式
    
    参数：
    bonus: 年终奖金额
    annual_income: 全年工资收入（不含年终奖）
    social_security: 全年专项扣除
    special_deductions: 全年专项附加扣除
    other_deductions: 其他扣除
    
    返回：
    (最优应纳税总额, 是否选择单独计税)
    """
    # 方式1：年终奖单独计税
    tax_salary = calculate_personal_income_tax(annual_income, social_security, special_deductions, other_deductions)
    tax_bonus = calculate_bonus_tax(bonus)
    total_tax_separate = tax_salary + tax_bonus
    
    # 方式2：年终奖合并计税
    total_income = annual_income + bonus
    total_tax_combined = calculate_personal_income_tax(total_income, social_security, special_deductions, other_deductions)
    
    # 选择最优方式
    if total_tax_separate < total_tax_combined:
        return total_tax_separate, True
    else:
        return total_tax_combined, False

# 主程序
def main():
    # 用户参数
    monthly_base = 38000        # 月base
    signing_bonus = 80000       # 第一个月签字费
    bonus_months = 3.5          # 年终奖月数
    start_month = 5             # 入职月份（5月）
    
    # 计算工作月数（5-12月共8个月）
    working_months = 12 - start_month + 1  # 5-12月共8个月
    
    # 计算每月五险一金个人缴纳和公司缴纳的住房公积金
    monthly_social_security, monthly_housing_fund_company = calculate_social_security(monthly_base)
    annual_social_security = monthly_social_security * working_months
    annual_housing_fund_company = monthly_housing_fund_company * working_months
    
    # 计算全年收入
    # base收入：38000 * 8个月
    annual_base = monthly_base * working_months
    # 签字费：80000元（一次性）
    # 年终奖：38000 * 3.5
    annual_bonus = monthly_base * bonus_months
    
    # 全年工资收入（不含年终奖）
    annual_salary_income = annual_base + signing_bonus
    # 全年总收入（含年终奖和公司缴纳的住房公积金）
    total_annual_income = annual_salary_income + annual_bonus
    # 加上公司缴纳的住房公积金
    total_annual_income_with_company_housing_fund = total_annual_income + annual_housing_fund_company
    
    # 计算最优个税
    total_tax, is_separate = calculate_optimal_bonus_tax(annual_bonus, annual_salary_income, annual_social_security)
    
    # 计算税后收入（公司缴纳的住房公积金不计入税后收入，因为它在公积金账户中，不是直接发放给个人的现金）
    after_tax_income = total_annual_income - annual_social_security - total_tax
    
    # 输出结果
    print("="*50)
    print("个人所得税计算结果")
    print("="*50)
    print(f"月base工资：{monthly_base}元")
    print(f"签字费：{signing_bonus}元")
    print(f"年终奖：{annual_bonus}元（{bonus_months}个月base）")
    print(f"入职时间：{start_month}月，本年工作月数：{working_months}个月")
    print(f"\n全年收入明细：")
    print(f"  - 月base收入（{working_months}个月）：{annual_base}元")
    print(f"  - 签字费：{signing_bonus}元")
    print(f"  - 年终奖：{annual_bonus}元")
    print(f"  - 全年工资总收入：{total_annual_income}元")
    print(f"  - 公司缴纳住房公积金（{working_months}个月）：{annual_housing_fund_company}元")
    print(f"  - 全年总收入（含公司住房公积金）：{total_annual_income_with_company_housing_fund}元")
    print(f"\n五险一金个人缴纳：")
    print(f"  - 月缴纳：{monthly_social_security:.2f}元")
    print(f"  - 全年缴纳：{annual_social_security:.2f}元")
    print(f"\n个人所得税：")
    print(f"  - 计税方式：{'单独计税' if is_separate else '合并计税'}")
    print(f"  - 全年应纳税额：{total_tax:.2f}元")
    print(f"\n税后收入：")
    print(f"  - 本年税后总收入：{after_tax_income:.2f}元")
    print(f"  - 月均税后收入：{after_tax_income / working_months:.2f}元")
    print(f"  - 注：公司缴纳的住房公积金计入公积金账户，不计入税后现金收入")
    print("="*50)

# 执行程序
if __name__ == "__main__":
    main()