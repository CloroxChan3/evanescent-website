import { renderToStaticMarkup } from 'react-dom/server'
import { writeFileSync } from 'node:fs'
import { Button } from '../src/components/ui/button'
import {
  Card,
  CardContent,
  CardHeader,
  CardTitle,
  CardDescription,
  CardFooter,
} from '../src/components/ui/card'
import { Input } from '../src/components/ui/input'
import { Label } from '../src/components/ui/label'
import { Badge } from '../src/components/ui/badge'
import { Alert } from '../src/components/ui/alert'

// Render the registry primitives to static attributes for Django templates.
// The native HTML forms do not require React hydration or client-side scripts.
const variants = {
  button: <Button />,
  'button-outline': <Button variant="outline" />,
  'button-destructive': <Button variant="destructive" />,
  card: <Card />,
  'card-header': <CardHeader />,
  'card-title': <CardTitle />,
  'card-description': <CardDescription />,
  'card-footer': <CardFooter />,
  'card-content': <CardContent />,
  input: <Input />,
  label: <Label />,
  badge: <Badge variant="outline" />,
  alert: <Alert variant="destructive" />,
}
const attributes = Object.fromEntries(
  Object.entries(variants).map(([name, component]) => {
    const markup = renderToStaticMarkup(component)
    const opening = markup.match(/^<\w+\s+([^>]+)>/)[1]
    const attrs = Object.fromEntries(
      [...opening.matchAll(/([\w-]+)="([^"]*)"/g)].map(([, k, v]) => [k, v]),
    )
    return [name, attrs]
  }),
)
writeFileSync(process.argv[2], JSON.stringify(attributes, null, 2) + '\n')
