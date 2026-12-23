import {projection, shapes, worldPath} from "@/lib/country-map";
const paths = shapes.map(shape => worldPath(shape)).join(" ");
export default function SampleMap({items, pick}) {
  return <svg viewBox="0 0 940 460" aria-label="Locations coded by GDELT" className="w-full">
    <path d={paths} fill="#28323d" stroke="#10161e" strokeWidth=".85"/>
    {items.map(item => {
      const p = projection([item.longitude,item.latitude]);
      if (!p) return null;
      return <g transform={'translate('+p.join(' ')+')'} key={item.id} onClick={()=>pick(item)} className="cursor-pointer">
        <title>{item.headline}</title>
        <circle r="11" fill="#ff692e" opacity=".19"/><circle r="4" fill="#ff804e" stroke="#1b1310"/>
      </g>
    })}
  </svg>
}
