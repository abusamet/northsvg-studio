from northsvg_studio import bundle_svg,validate_svg
svg=bundle_svg('gold compass center rotate and red circle left, animate, music "NorthSVG"')
print(validate_svg(svg))
open('out.svg','w').write(svg)
print('wrote out.svg',len(svg))
