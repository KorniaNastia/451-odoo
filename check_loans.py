loans = env['library.loan'].sudo().search([])
print("TOTAL LOANS:", len(loans))
for l in loans:
    print("LOAN:", l.id, "STATE:", l.state, "COPY:", l.copy_id.display_name, "MEMBER:", l.member_id.name)
rules = env['ir.rule'].search([('model_id.model', '=', 'library.loan')])
for r in rules:
    print("RULE:", r.id, r.name, "GROUPS:", r.groups.mapped('name'), "DOMAIN:", r.domain_force)
