"""The question templates, one file per topic.

To add a topic, write a new file here and add it to MODULES. A new template in an existing file is
picked up without any further step.
"""
from ..drafting import Template
from . import (averages, budgets, computational, conversions, functions, geometry, inequalities, interest, linear,
               number_properties, percents, probability, profit, quadratics, ratio, sets, speed,
               statistics, tables, work)

MODULES = (percents, profit, averages, ratio, number_properties, linear, computational, interest,
           speed, work, statistics, tables, conversions, budgets, probability, functions, quadratics, inequalities,
           geometry, sets)

TEMPLATES = tuple(t for module in MODULES for t in vars(module).values() if isinstance(t, Template))
