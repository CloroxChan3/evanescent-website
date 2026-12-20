import { Separator } from './ui/separator'

export default function SectionLabel({ number, name }) {
  return (
    <div className="section-label">
      <span className="section-number">{number}</span>
      <span>{name}</span>
      <Separator />
    </div>
  )
}
