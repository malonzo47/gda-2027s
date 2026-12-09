-- motif.lua: inline a page's SVG motif into its title block.
--
-- A page names its motif in front matter (`motif: dataframe`). This filter
-- reads _motifs/<name>.svg and stores the markup in the metadata field
-- `motif-svg`, which the title-block partial (_partials/title-block.html)
-- places in the page header.
--
-- Why inline instead of <img src="...svg">: an <img> SVG can't see the page's
-- CSS, so it couldn't recolor per draft. Inline SVG picks up the custom
-- properties (--m-ink, --m-fill-1 ...) that each draft's SCSS sets.
--
-- Session landing pages (`landing: true`) without a motif get the themed
-- fallback. Reading pages get no motif at all, by design: they stay calm.

local function read_file(path)
  local fh = io.open(path, "r")
  if not fh then return nil end
  local s = fh:read("a")
  fh:close()
  return s
end

function Meta(meta)
  local name = meta.motif and pandoc.utils.stringify(meta.motif) or nil
  if (name == nil or name == "") and meta.landing then
    name = "fallback"
  end
  if name == nil or name == "" then return meta end

  local dir = quarto.project.directory .. "/_motifs/"
  local svg = read_file(dir .. name .. ".svg") or read_file(dir .. "fallback.svg")
  if svg then
    meta["motif-svg"] = pandoc.RawBlock("html", svg)
    meta["motif-name"] = name
  end
  return meta
end
