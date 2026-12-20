-- Practical AIDLC: turn chapter conventions into styled boxes (LaTeX output only).
local function raw(s) return pandoc.RawBlock("latex", s) end
local WRAP = {["Key takeaways"] = "takeaways", ["Practical questions"] = "questions"}

function Para(p)
  local first = p.content[1]
  if first and first.t == "Strong" and pandoc.utils.stringify(first):match("^Learning objective") then
    local rest = pandoc.List()
    for i = 2, #p.content do rest:insert(p.content[i]) end
    while rest[1] and (rest[1].t == "Space" or rest[1].t == "SoftBreak") do table.remove(rest, 1) end
    return {raw("\\begin{objective}"), pandoc.Para(rest), raw("\\end{objective}")}
  end
  if first and first.t == "Strong" and pandoc.utils.stringify(first):match("^Running example") then
    local rest = pandoc.List()
    for i = 2, #p.content do rest:insert(p.content[i]) end
    while rest[1] and (rest[1].t == "Space" or rest[1].t == "SoftBreak") do table.remove(rest, 1) end
    return {raw("\\begin{example}"), pandoc.Para(rest), raw("\\end{example}")}
  end
  if first and first.t == "Emph" and pandoc.utils.stringify(first):match("^This is the next chapter") then
    return {raw("\\begin{notebox}"), pandoc.Para(first.content), raw("\\end{notebox}")}
  end
end

local DIVS = {roadmap=1, keyterms=1, realworld=1, tryit=1, troubleshoot=1, realmodel=1, foryou=1, figdesc=1}

function Div(d)
  for _, c in ipairs(d.classes) do
    if DIVS[c] then
      local out = pandoc.List({raw("\\begin{" .. c .. "}")})
      out:extend(d.content)
      out:insert(raw("\\end{" .. c .. "}"))
      return out
    end
  end
end

function Pandoc(doc)
  local out, open = pandoc.List(), nil
  for _, b in ipairs(doc.blocks) do
    if b.t == "Header" and b.level <= 2 and open then out:insert(raw("\\end{" .. open .. "}")); open = nil end
    if (b.t == "RawBlock" and b.text:match("\\part") or b.t == "RawBlock" and b.text:match("\\appendix")) and open then
      out:insert(raw("\\end{" .. open .. "}")); open = nil
    end
    local env = b.t == "Header" and b.level == 2 and WRAP[pandoc.utils.stringify(b)]
    if env then out:insert(raw("\\begin{" .. env .. "}")); open = env else out:insert(b) end
  end
  if open then out:insert(raw("\\end{" .. open .. "}")) end
  return pandoc.Pandoc(out, doc.meta)
end
